# buscar-unifi

Herramienta CLI para Linux en **modo escucha continua** que identifica Access Points **Ubiquiti UniFi** conectados directamente al puerto Ethernet (LAN) de tu PC (mediante inyector PoE), mostrando en tiempo real:

- **Dirección MAC** y verificación de fabricante **Ubiquiti Networks** (OUI)
- **Dirección IP** actual (por UBDP, ARP, IPv4, DHCP o LLDP)
- **Diagnóstico automático de estado**: si el AP está **formateado / de fábrica** (`192.168.1.20`, `default=true`) o **no formateado** (IP previa como `172.x.x.x` / `10.x.x.x`, adoptado o con VLAN 802.1Q)
- **Detalles extra**: modelo, hostname, firmware, uptime, gateway que está buscando por ARP, VLAN 802.1Q y estado del enlace físico del cable

No requiere configurar IP manual en tu tarjeta de red ni tener servidor DHCP: escucha directamente en capa 2 usando `tshark`.

---

## Conexión directa recomendada

```text
PC (Ethernet) ◄─── puerto LAN [Inyector PoE] puerto POE ───► AP UniFi
```

---

## Requisitos

- Linux con **Python 3.9+** (solo librería estándar, sin dependencias de `pip`)
- **`tshark`** (`wireshark-cli`)

### Instalar `tshark` y habilitar captura sin `sudo`

```bash
# Fedora / RHEL
sudo dnf install wireshark-cli

# Ubuntu / Debian
sudo apt install tshark

# Arch Linux
sudo pacman -S wireshark-cli
```

Para ejecutar `buscar unifi` sin `sudo`, agrega tu usuario al grupo `wireshark` (y vuelve a iniciar sesión):

```bash
sudo usermod -aG wireshark "$USER"
```

---

## Instalación

```bash
git clone https://github.com/FabianPalacios2512/buscar-unifi.git
cd buscar-unifi
./install.sh
```

Esto crea enlaces simbólicos en `~/.local/bin/buscar` y `~/.local/bin/buscar-unifi`.

Para desinstalar:

```bash
./uninstall.sh
```

---

## Uso y funciones especiales

```bash
# Modo escucha continua en vivo (hasta presionar Ctrl+C)
buscar unifi

# Ver guía completa de funciones especiales, protocolos y estados
buscar unifi --info

# Detenerse automáticamente apenas detecte MAC + IP del AP
buscar unifi --once

# Especificar manualmente una interfaz (ej. adaptador USB-Ethernet)
buscar unifi -i enp0s31f6

# Listar interfaces Ethernet y verificar enlace físico
buscar unifi --listar

# Desactivar el pitido de alerta al detectar un AP
buscar unifi --sin-sonido

# Ver ayuda rápida o versión
buscar unifi --help
buscar unifi --version
```

---

## Cómo interpreta el estado del AP

| Estado | Significado |
|---|---|
| **FORMATEADO / DE FÁBRICA** | Anuncia la IP fallback `192.168.1.20` sin VLAN y/o UBDP confirma `default=true`. |
| **NO FORMATEADO** | Tiene una IP previa distinta (`172.x.x.x`, `10.x.x.x`, etc.), tráfico etiquetado en **VLAN 802.1Q**, o UBDP reporta `default=false` (adoptado). |
| **ESPERANDO IP...** | Se detectó la MAC al arrancar (DHCP Discover / IPv6). Un AP de fábrica sin DHCP toma `192.168.1.20` en ~30–60 segundos. |

---

## Protocolos analizados

- **UBDP (UDP 10001)**: captura pasiva + sondas activas v1/v2 (IP, MAC, modelo, hostname, firmware, uptime, `default`, `dhcp_client`).
- **ARP**: detecta IPs estáticas/previas, fallback `192.168.1.20` y el gateway que intenta alcanzar el AP.
- **DHCP**: detecta solicitudes de IP previa (`requested_ip_address`), hostname y vendor class (`ubnt`).
- **VLAN 802.1Q**: identifica si el AP trae una VLAN de gestión configurada.
- **LLDP / DNS / IPv4 / IPv6**: enriquece el perfil del AP y detecta la MAC incluso antes de tener IPv4.

---

## Pruebas unitarias

```bash
python3 -m unittest discover -s tests -v
```

---

## Licencia

[MIT](LICENSE)
