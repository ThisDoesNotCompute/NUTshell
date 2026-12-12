Setup steps in Synology:

1. Open Control Panel → Hardware & Power → UPS. Check Enable network UPS server, then click Permitted Synology NAS Devices, and add 127.0.0.1. Click Apply.
2. SSH needs to be temporarily enabled. In Control Panel, open Terminal & SNMP and click Enable SSH service. Click Apply. (You can turn it off again when NUTshell is up and running.)
3. If you haven't already, install Container Manager from the Package Center.
4. Add the directories for the container. SSH into the Synology and run these commands:
```
sudo -i
mkdir -p /volume1/docker/nutshell/data
```
5. If you are adding devices that NUTshell will use SSH to connect to, generate a keypair:
```
ssh-keygen -t rsa -b 4096 -f /volume1/docker/nutshell/keys/nutshell_key -N ""
chmod 600 /volume1/docker/nutshell/keys/nutshell_key
cat /volume1/docker/nutshell/keys/nutshell_key.pub
```
6. Copy the output of the last command and save it somewhere, you'll need it later. This is your SSH public key.
7. Copy the NUTshell files into the root of the NUTshell folder. (You can do this through File Station in the Synology web UI, SMB from your computer, or the SSH session.)
8. Build and start the container:
```
cd /volume1/docker/nutshell
docker compose up -d --build
```
