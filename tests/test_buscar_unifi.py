import importlib.machinery
import importlib.util
import struct
import sys
import unittest
from pathlib import Path

SCRIPT_PATH = Path(__file__).resolve().parent.parent / "bin" / "buscar-unifi"


def load_module():
    loader = importlib.machinery.SourceFileLoader("buscar_unifi_mod", str(SCRIPT_PATH))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    assert spec is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[loader.name] = mod
    loader.exec_module(mod)
    return mod


mod = load_module()


def make_tshark_line(**kwargs: str) -> str:
    idx = {name: i for i, name in enumerate(mod.TSHARK_FIELDS)}
    cols = [""] * len(mod.TSHARK_FIELDS)
    for k, v in kwargs.items():
        cols[idx[k]] = v
    return "\t".join(cols)


class TestBuscarUnifi(unittest.TestCase):
    def setUp(self) -> None:
        self.oui_db = mod.load_oui_db()
        self.scanner = mod.UnifiScanner("lo", self.oui_db, bell=False)
        self.scanner.local_mac = "c0:18:03:83:51:e3"

    def test_ignores_local_mac(self) -> None:
        line = make_tshark_line(
            **{
                "eth.src": "c0:18:03:83:51:e3",
                "arp.src.proto_ipv4": "192.168.1.100",
            }
        )
        self.scanner.process_tshark_line(line)
        self.assertEqual(len(self.scanner.devices), 0)

    def test_detects_non_formatted_ap_with_static_ip_and_vlan(self) -> None:
        line = make_tshark_line(
            **{
                "eth.src": "74:83:c2:11:22:33",
                "vlan.id": "20",
                "arp.src.hw_mac": "74:83:c2:11:22:33",
                "arp.src.proto_ipv4": "172.16.20.45",
                "arp.dst.proto_ipv4": "172.16.20.1",
            }
        )
        self.scanner.process_tshark_line(line)
        dev = self.scanner.devices["74:83:c2:11:22:33"]
        self.assertTrue(dev.is_ubiquiti)
        self.assertIn("172.16.20.45", dev.ips)
        self.assertIn("172.16.20.1", dev.gateways)
        self.assertIn(20, dev.vlans)
        level, _, _ = dev.diagnose()
        self.assertEqual(level, "configured")

    def test_detects_factory_default_ap_flow(self) -> None:
        self.scanner.process_tshark_line(
            make_tshark_line(
                **{
                    "eth.src": "f4:92:bf:aa:bb:cc",
                    "udp.srcport": "68",
                    "udp.dstport": "67",
                    "dhcp.option.vendor_class_id": "ubnt",
                }
            )
        )
        dev = self.scanner.devices["f4:92:bf:aa:bb:cc"]
        self.assertEqual(dev.diagnose()[0], "waiting")

        self.scanner.process_tshark_line(
            make_tshark_line(
                **{
                    "eth.src": "f4:92:bf:aa:bb:cc",
                    "udp.dstport": "10001",
                    "ubdp.ip": "192.168.1.20",
                    "ubdp.model": "U6-Lite",
                    "ubdp.hostname": "UBNT",
                    "ubdp.firmware": "6.6.77",
                    "ubdp.default": "True",
                    "ubdp.dhcp_client": "True",
                }
            )
        )
        self.assertEqual(dev.diagnose()[0], "default")
        self.assertEqual(dev.model, "U6-Lite")

    def test_adopted_ap_on_fallback_ip_is_configured(self) -> None:
        self.scanner.process_tshark_line(
            make_tshark_line(
                **{
                    "eth.src": "e0:63:da:44:55:66",
                    "ubdp.ip": "192.168.1.20",
                    "ubdp.default": "False",
                }
            )
        )
        dev = self.scanner.devices["e0:63:da:44:55:66"]
        self.assertEqual(dev.diagnose()[0], "configured")

    def test_raw_ubdp_tlv_parser(self) -> None:
        mac_bytes = bytes.fromhex("7483c2aabbcc")
        ip_bytes = bytes([172, 20, 1, 55])
        tlvs = (
            struct.pack("!BH", 0x02, 10) + mac_bytes + ip_bytes
            + struct.pack("!BH", 0x0C, 6) + b"U7-Pro"
            + struct.pack("!BH", 0x17, 1) + b"\x00"
        )
        pkt = struct.pack("!BBH", 2, 6, len(tlvs)) + tlvs
        parsed = mod.parse_ubdp_raw_tlv(pkt.hex())
        self.assertEqual(parsed["ips"], ["172.20.1.55"])
        self.assertEqual(parsed["model_short"], "U7-Pro")
        self.assertIs(parsed["default"], False)


if __name__ == "__main__":
    unittest.main()
