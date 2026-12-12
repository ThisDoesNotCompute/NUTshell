To set up NUTshell on a Synology NAS using Container Manager, follow these steps. This assumes you have a UPS connected to the NAS via USB, and that DSM supports it.

1. Open Control Panel → Hardware & Power → UPS. Click Enable network UPS server, then click Permitted Synology NAS Devices, and add 127.0.0.1. Click Apply.
2. If you haven't already, install Container Manager from the Package Center.
3. You most likely have a folder named docker in the root of one of your volumes. Open it, then create a new folder named nutshell
4. Download the NUTshell project from GitHub as a ZIP file, and save it to the nutshell folder you created.
5. Using File Station within the DSM web UI:
- Select the ZIP file, then click the Action menu and choose Extract --> Extract Here
- Open the NUTshell-main folder that was extracted, then select everything inside it
- Click the Action menu and choose Copy to/Move to --> Move to...
- Navigate to the root nutshell folder, then click OK
- In the File Station explorer view, back up one level to the root nutshell folder, and the extracted files should be there
- Delete the empty NUTshell-main and .zip files
6. Open Container Manager, then click the Project tab.
7. Click Add. Enter nutshell as the project name, then click Set Path and select the root nutshell folder.
8. You'll receive a prompt about there being an existing docker-compose.yml file. Choose the "Use existing" option and click OK, then click Next.
9. Leave the "Set up web portal" option unchecked, then click Next.
10. Make sure the "Start the project" option is checked, then click Done.
11. When the container is up and running, you can reach the NUTshell interface by browsing to http://<your Synology's address>:8095
