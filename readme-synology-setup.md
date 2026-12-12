Setup steps in Synology:

1. Open Control Panel → Hardware & Power → UPS, check Enable network UPS server, click Permitted Synology NAS Devices, add 127.0.0.1. Click Apply.
2. Add the directories for the container. SSH into the Synology and run these commands:
	sudo -i
	mkdir -p /volume1/docker/nutshell/data
3. If you are adding devices that NUTshell will use SSH to connect to, generate a keypair. Run these commands:
	ssh-keygen -t rsa -b 4096 -f /volume1/docker/nutshell/juniper_ups_key -N ""
	chmod 600 /volume1/docker/nutshell/juniper_ups_key
	cat /volume1/docker/nutshell/juniper_ups_key.pub
4. Copy the output of the last command and save it somewhere, you'll need it later.
5. Copy the NUTshell files into the folder for the container.
6. Build and start the container. Run these commands:
	cd /volume1/docker/nutshell
	docker compose up -d --build