To set up a Palo Alto Networks PAN-OS device for use with NUTshell, follow these steps.

1. Log into the firewall and go to Device --> Administrators.
2. Create a new user. Supply a username and secure password, and set the role to Superuser. (This is an unfortunate limitation of PAN-OS; only the Superuser role can invoke the shutdown command. Be sure to keep this password safe, and do not use NUTshell to manage critical production systems!)
3. Retrieve the API key. In a Web browser, enter this URL, editing as appropriate:
```
https://<firewall-address>/api/?type=keygen&user=<username>&password=<password>
```
4. In the output, copy the API key it returns and enter it in the NUTshell config screen.
