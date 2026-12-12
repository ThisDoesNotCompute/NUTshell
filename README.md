# NUTshell
Docker-based solution to safely shut down devices that can't run a NUT agent.

## The problem
NUT (Network UPS Tools) is a fantastic piece of software that lets you safely shut down computers if the uninterruptible power supply that they're connected to runs low on battery. It can act as a server or a client, but the catch is that it has to be running on the computer itself in order to shut it down. This is problematic if you have other devices on the same UPS, like network switches or firewalls, that have locked-down firmware that doesn't accommodate installing NUT directly.

## The solution
NUTshell can bridge that gap. It's a NUT client that will pick up a shutdown message, then connect to devices you've configured and issue a shutdown command. It offers basic UPS monitoring statistics (status, current load, estimated runtime), has a plugin-based architecture, and works with NUT servers running either locally or remotely. (It's especially friendly to Synology users running Container Manager, but isn't proprietary to that platform.)

## An important message
I'm going to be very transparent here. This project (and its name) was entirely my idea. I'm not an expert with NUT or its ecosystem, so it's possible or even likely that NUTshell overlaps with work others have done. I just had a problem -- a Synology NAS, a Juniper network switch, and a Palo Alto firewall -- all connected to the same UPS, and I didn't want to worry about the latter devices experiencing dirty shutdowns in the event of a power failure. I did some basic research, didn't find anything that obviously fit the bill, then started thinking about what would, to me, make for a good solution.

I'm not a software developer. I'm a network and systems admin, and I could have probably hacked together some scripts to get the job done. But then I'd have a bespoke solution that would require customization for others to use. I'm not an AI proponent -- I don't go out of my way to use it, and I do have concerns about how much people have come to rely on it -- but at the same time, it *can* be a useful and time-saving tool if used correctly. I decided that, if I was going to build a tool, I might as well make it flexible and open for others to benefit from.

A substantial portion of the code in this project was written by Google Gemini, and accordingly I've given it an MIT license. (All documentation, including this one, was written by hand.) I gave Gemini clear guidelines as to what I wanted the code to do and how it should work, and I went through several iterations fixing bugs, making tweaks, and asking for new features as they came to mind. Some people will think this is OK, and others will not. If you're in the latter camp and are still reading this, I would love for human review (and improvement) of this project. So if you're familiar with the components it uses and think it's a neat concept, maybe we can get it to a point where concerns about AI-generated code are no longer relevant.

## How it works
NUTshell is straightforward. It's a Docker container for Alpine Linux with the Flask web engine, and is written in Python. It uses an embedded upsmon client to poll a NUT server. It has a lightweight Web interface that runs on port 8095. Based on the trigger you've chosen -- the forced shutdown alert, UPS runtime remaining, or UPS battery percentage remaining -- it will then invoke scripts or commands for the devices you've configured. 

The device types are plugin-based using parameters in a JSON file, and the commands can be run either through SSH or Web API. These profiles are, logically, stored in the profiles directory, and can be added/removed on the fly. (My Juniper and Palo Alto devices happened to be great examples of this; the former uses SSH and the latter uses an XML API.) In the case of SSH devices, NUTshell supports public key auth, and API devices only the API key is needed. Thus, NUTshell doesn't store explicit username/password credentials. It's worth noting, however, that in the very least the access required of the devices needs to accommodate shutting them down, and in some cases (such as with Palo Alto firewalls) the access must be much broader, up to or including superuser-level permissions. 

**I do not recommend running NUTshell in a production environment as it's simply not hardened enough to fulfill modern network security requirements.** It's intended as a homelab tool, though maybe some day it can (safely) grow beyond that.

## How to install
I chose a Docker container for simplicity and portability, so if you're familiar with Docker, you probably already know how to install it. Fire the container up, browse to its IP on port 8095, and start clicking buttons.

If you're a Synology user, check out readme-synology-setup.md for more specific instructions.

## I welcome your contributions
If you can help with reviewing code, finding bugs, or contributing more profiles, that would be awesome! I would love for NUTshell to move beyond being a one-off thing that I built for myself.
