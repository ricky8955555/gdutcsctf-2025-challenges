#!/bin/sh

pwdgen-daemon.py &

sleep 1s  # wait for server start.

# modify root password

password=$(pwdgen.py -l60)
echo "root:$password" | chpasswd 2> /dev/null

# add player user

adduser player -D

# modify player password

password=$(pwdgen.py -l60)
echo $password > /var/lib/attackr/password.txt
echo "player:$password" | chpasswd 2> /dev/null

dropbear -RFEwgjk
