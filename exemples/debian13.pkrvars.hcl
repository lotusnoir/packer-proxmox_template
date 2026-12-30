#----------------------------------------------------------------------------------
# Variable definition file to build the Debian 13 image (preseed read over HTTP)
#----------------------------------------------------------------------------------
# https://cdimage.debian.org/debian-cd/13.8.0/amd64/iso-cd/

### Hypervisor
proxmox_host     = "192.168.51.1:8006"
proxmox_skip_tls = true
proxmox_node     = "geekom"
proxmox_username = "packer@pve"
proxmox_password = "packer"

### Boot ISO
iso_download     = true
iso_storage_pool = "local"
iso_url          = "https://cdimage.debian.org/debian-cd/13.8.0/amd64/iso-cd/debian-13.8.0-amd64-netinst.iso"
iso_checksum     = "3770c7a54890f7574a68a8b402e553806a81d6bccfb379554caad3a9a857931e"

### VM, EFI
vm_name         = "template-linux-debian-13"
vm_memory       = 4096
vm_cpu_cores    = 2
vm_bios         = "ovmf"
vm_machine_type = "q35"
efi_config      = [{ efi_storage_pool = "local-lvm" }]
tags            = ["debian-13", "template"]

### Disk
disk_storage_pool = "local-lvm"
disk_size         = "10G"
disk_discard      = true
disk_ssd          = true

### Installation
boot_command = [
  "e<down><down><down><end>",
  "netcfg/disable_autoconfig=true ",
  "netcfg/use_autoconfig=false ",
  "netcfg/get_ipaddress=192.168.49.33 ",
  "netcfg/get_netmask=255.255.252.0 ",
  "netcfg/get_gateway=192.168.48.1 ",
  "netcfg/get_nameservers=1.1.1.1 ",
  "netcfg/confirm_static=true ",
  "preseed/url=http://{{ .HTTPIP }}:{{ .HTTPPort }}/preseed.cfg ",
  "auto=true ",
  "priority=critical ",
  "<f10>"
]
http_content = {
  "/preseed.cfg" = { template = "../packer-unattended_distrib_files/linux/debian/preseed.pkrtpl" }
}
root_password   = "strongpass"
ssh_username    = "ansible"
ssh_password    = "strongpass"
net_ip          = "192.168.49.33"
net_gateway     = "192.168.48.1"
net_netmask     = "255.255.252.0"
net_dns         = "1.1.1.1"
timezone        = "Europe/Paris"
keyboard_layout = "fr"
filesystem_type = "xfs"
disk_swap_size  = 4096

### Connection: the answer file does not install the QEMU agent, so Packer needs the IP address
qemu_agent = false
ssh_host   = "192.168.49.33"

### Provisionning Ansible
ansible_path   = "exemples/ansible"
ansible_groups = ["os_debian13", "groups_packer_build"]
