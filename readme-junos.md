To set up a Junos device for use with NUTshell, follow these steps.

1. Make sure you've created an SSH keypair on the system that's running NUTshell, and store the files in the root of the NUTshell container.
2. SSH into the Juniper device and enter edit mode.
3. Create a new login class that allows only running the power-off command:
```
set system login class ups-shutdown-class permissions maintenance
set system login class ups-shutdown-class allow-commands "request system power-off"
set system login class ups-shutdown-class deny-commands ".*"
```
4. Create a service account tied to that login class and set it for SSH public key auth:
```
	set system login user ups-shutdown class ups-shutdown-class
	set system login user ups-shutdown authentication ssh-rsa "<ssh-public-key>"
```
5. Commit the changes.
