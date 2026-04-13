#!/bin/bash
# Watchdog: keeps the French bot alive forever
# Checks every 30 seconds, restarts if dead

LOG="/home/ubuntu/french_bot/watchdog.log"
BOT_SERVICE="french-bot"

while true; do
    # Check if service is active
    STATUS=$(systemctl is-active "$BOT_SERVICE" 2>/dev/null)
    
    if [ "$STATUS" != "active" ]; then
        echo "[$(date)] Bot is $STATUS — restarting..." >> "$LOG"
        systemctl restart "$BOT_SERVICE"
        sleep 5
        NEW_STATUS=$(systemctl is-active "$BOT_SERVICE" 2>/dev/null)
        echo "[$(date)] After restart: $NEW_STATUS" >> "$LOG"
    else
        echo "[$(date)] Bot is running OK" >> "$LOG"
    fi
    
    # Keep log file small (last 200 lines)
    tail -200 "$LOG" > "${LOG}.tmp" && mv "${LOG}.tmp" "$LOG"
    
    sleep 30
done
