from dotenv import load_dotenv
import os, time
from os import getenv

def get_token() -> str:
    load_dotenv()
    return getenv("TOKEN")

    

#imports
import random
import asyncio
import discord
from discord.ext import commands
#from discord import Intents  # Explicitly import Intents
import re
import colorama
from colorama import Fore


# logging and rate limit ditection
import logging

# attach to the discord.http logger
http_logger = logging.getLogger("discord.http")
http_logger.setLevel(logging.WARNING)  # ensure warnings are seen

class RateLimitHandler(logging.Handler):
    def __init__(self, bot):
        super().__init__()
        self.bot = bot

    def emit(self, record):
        msg = record.getMessage().lower()
        if "rate" in msg and "limit" in msg:
            now = time.time()
            # record timestamp
            if not hasattr(self.bot, "_rate_timestamps"):
                self.bot._rate_timestamps = []
            self.bot._rate_timestamps.append(now)

            # set defensive block period (example: 10 seconds)
            # NOTE: you can change the constant; this is not an evasion trick, just a pause
            block_secs = 10
            self.bot._rate_limit_block_until = max(getattr(self.bot, "_rate_limit_block_until", 0), now + block_secs)



#owo variables
win =["<:heart:417475705899712522> <:heart:417475705899712522> <:heart:417475705899712522>","<:cherry:417475705178161162> <:cherry:417475705178161162> <:cherry:417475705178161162>","<:cowoncy:417475705912426496> <:cowoncy:417475705912426496> <:cowoncy:417475705912426496>","<:o_:417475705899843604> <:w_:417475705920684053> <:o_:417475705899843604>"]

loss=["<:cherry:417475705178161162> <:eggplant:417475705719226369> <:cowoncy:417475705912426496>"]

tie =["<:eggplant:417475705719226369> <:eggplant:417475705719226369> <:eggplant:417475705719226369>"]

warnings = ["are you a real human? Please use the link below so I can check! <:blank:427371936482328596> **|** Please complete this within 10 minutes or it may result in a ban!","! Please complete your captcha to verify that you are human!","⚠️"]


# prefix setup
fix = ','
prefix = fix

# intents
#intents = discord.Intents.all() 
#intents.message_content = True 

# allowed users
ALLOW_LIST = [1206904635420450856, 1224586547299487806, 621623848017723412, 13001315425421]


class MyClient(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix= lambda bot, msg: fix)
        self.allowed_users = ALLOW_LIST
        
        # rate-limit / protection state
        self._rate_timestamps = []            # list of recent rate-limit times
        self._rate_limit_block_until = 0.0    # epoch time until which bot will pause sending
        
        self.current_vc = None  # Track the active VC
    async def join_vc(self, channel):
        """Joins a voice channel, prevents duplicate joins, and starts monitoring."""
        if self.current_vc:
            if self.current_vc.channel.id == channel.id:
                print(f"[DEBUG] Already connected to {channel.name}.")
                return
            else:
                await channel.send(f"I'm already in {self.current_vc.channel.name}. Leave it first.")
                return

        try:
            print(f"[INFO] Joining VC: {channel.name} ({channel.id})")
            self.current_vc = await channel.connect()
            print(f"[SUCCESS] Connected to {channel.name}.")
            print(self.current_vc)

            # Start monitoring task
            self.monitor_task = asyncio.create_task(self.monitor_vc())
        except Exception as e:
            print(f"[ERROR] Failed to join VC: {e}")

    async def leave_vc(self):
        """Leaves the voice channel and stops monitoring."""
        if self.current_vc:
            print(f"[INFO] Leaving VC: {self.current_vc.channel.name}")
            await self.current_vc.disconnect()
            self.current_vc = None  # Reset active VC

            # Stop monitoring task
            if self.monitor_task:
                self.monitor_task.cancel()
                self.monitor_task = None
        else:
            print("[DEBUG] Not in any VC.")
        
    async def monitor_vc(self):
        """Checks if bot is disconnected and tries to reconnect."""
        while True:
            await asyncio.sleep(3)
            if self.current_vc and not self.current_vc.is_connected():
                print("[WARNING] Disconnected from VC, attempting to reconnect...")
                try:
                    channel = self.current_vc.channel
                    self.current_vc = await channel.connect()
                    print(f"[SUCCESS] Reconnected to {channel.name}.")
                except Exception as e:
                    print(f"[ERROR] Reconnection failed: {e}")
                    self.current_vc = None
                    break

    async def on_ready(self):
        print(f'Logged in as {self.user}!')
    				
    async def on_message(self, message):
        
        #if not message.author.bot:
#        	return

        # Allow command processing
        await self.process_commands(message)
        # Prefix command
        if message.content.startswith(fix + "prefix"):
            await handle_prefix(message, self)

        # Stop command
        elif message.content.startswith(fix + "logout"):
            await handle_stop(message, self)

        # Spam command
        elif message.content.startswith(fix + "spam"):
            await handle_spam(message, self)
        
        #auto owo command
        elif message.content.startswith(fix + "autofarm"):
            await handle_owofarming(message,self)
         
        #stopauto owo command
        elif message.content.startswith(fix + "stopautofarm"):
            await handle_stop_owofarming(message,self)
            
        #auto owo command
        elif message.content.startswith(fix + "autoowo"):
            await autoslots(message, self)
            
        #elif message.content.startswith(fix + "endautoowo"):
#            await autoowooff(message, self)

        if message.content.startswith(fix+"joinvc "):
            await handle_joinvc(message, self)
        
        elif message.content.startswith(fix+"leavevc"):
            await handle_leavevc(message, self)
        
        elif message.content.startswith(fix + "selfpurge ") or message.content.startswith(fix + "spurge "):
            await handle_selfpurge(message, self)

        elif message.content.startswith(fix + "purge "):
        	await handle_purge(message, self)
        # elif message.content.startswith(fix + "check owo"):
        #     await get_owo_cash(self, message.channel)
        	
        	
client = MyClient()

handler = RateLimitHandler(client)   

http_logger.addHandler(handler)


async def handle_prefix(message, self):
    if message.author.id in self.allowed_users:
        content = message.content[len(fix + "prefix"):].strip()
        if content:
            fix = content
            await message.channel.send(f'The current prefix is now: "{fix}"')
        else:
            await message.channel.send("Please provide a new prefix.")
    else:
        await message.channel.send("You can't use this command.")

              
async def handle_spam(message, self):
    await message.delete()
    content = message.content[len(fix + "spam "):].strip()
    match = re.match(r"(\d+)\s+(.*)", content)

    if not match:
        await message.channel.send("Invalid format. Use: `,spam <count> <message>`")
        return

    count = int(match.group(1))
    spam_message = match.group(2)
    if message.author.id not in self.allowed_users:
        if not message.author == self.user:
            return await message.channel.send(f"You can't use this command. Tried spam count: {count}")
    elif count > 5000000:  # Limit to prevent abuse
        return await message.channel.send("You can only spam up to 50 messages at a time.")
 
    await message.channel.send(f"Spamming your message {count} times...", delete_after=1)
    for i in range(count):
        if getattr(client, "_recently_rate_limited", False):
            client._recently_rate_limited = False
        try:
            await message.channel.send(spam_message)
            await asyncio.sleep(random.uniform(1,1.7))
        except Exception as e:
            print(f"Error while sending message: {e}")

async def handle_stop(message, self):
    if message.author == self.user:
        await message.channel.send("The bot is shutting down...")
        await client.close()
    else:
        await message.channel.send("You can't use this command.")                                       
                                                             
async def handle_owofarming(message, self):
    await message.delete()
    await message.channel.send('auto OwO  is now **enabled**!')
    global dmcs
    dmcs = True
    while dmcs:
            await asyncio.sleep(5)
            await message.channel.send('owoh')
            print(f"{Fore.GREEN}succefully owoh")
            await asyncio.sleep(15)
            await message.channel.send('owo sell all')
            #print(f"{Fore.GREEN}succefully sell")
#            await message.channel.send('owo flip 500')
#            print(f"{Fore.GREEN}succefully owo flip 500")
            #await asyncio.sleep(10)
            await message.channel.send('owo cash')
            print(f"{Fore.GREEN}succefully cash")
            #await asyncio.sleep(13)


async def handle_stop_owofarming(message, self):
    await message.delete()
    await message.channel.send('auto OwO is now **disabled**!')
    global dmcs
    dmcs = False
    

async def get_owo_cash(self, channel):
    """Check OwO cash balance and return int value."""
    try:
        # Send command
        await channel.send("owocash")
        
        # Wait a little for OwO response
        await asyncio.sleep(2)

        # Scan last 5 messages to find OwO reply
        async for msg in channel.history(limit=5):
            if msg.author.id == 408785106942164992:  # OwO bot ID
                txt = msg.content.lower()
                
                # Expected pattern example:
                # "<:cowoncy...> | user, you currently have 1,234,567 cowoncy!"
                if "cowoncy" in txt:
                    # Extract number only
                    numbers = ''.join(c for c in txt if c.isdigit())
                    if numbers:
                        channel.send(numbers)
                        return int(numbers)

        return None  # OwO message not found

    except Exception as e:
        print(f"[OwO Cash ERROR]: {e}")
        return None


async def autoslots(message, self):
    global owoslots, START_BET
    owoslots = True
    START_BET = 1000
    if not error_owo:
        bet = START_BET
        times_sloted = 0

    while owoslots:
        try:
            await message.channel.send(f"owoslots {bet}")
            await asyncio.sleep(random.uniform(5, 7))
            times_sloted += 1
            
            async for message in message.channel.history(limit=2):
                if message.author.id == 408785106942164992:  # OwO Bot ID
                    msg_content = message.content.lower()
                    if any(pattern in msg_content for pattern in warnings):
                        await message.channel.send("<@1206904635420450856> come fast and do captha")
                        owoslots = False
                        break            
                    if any(pattern in msg_content for pattern in win):
                        print("Win detected")
                        bet = START_BET 
                        await message.channel.send("Won")
                        await message.channel.send("owocash")
                    elif any(pattern in msg_content for pattern in tie):
                        print("Tie detected")
                        await message.channel.send("Tie detected")
                    
                    elif any(pattern in msg_content for pattern in loss):
                        bet *= 2
                        await message.channel.send("lost")
                        print("loss detected")
                    
                    else:
                         bet *= 2
                         await message.channel.send("lost")
                         print("loss detected")            
                    if bet > 128000:
                        bet = START_BET 
                        print(f"next bet: {bet}")
                    
                    break  # Stop checking after finding OwO bot's response

            # Random delay (12-17 sec)
            await asyncio.sleep(random.uniform(12, 14))
            
            # Random sleep to not get banned by owo (10-20min)
            if times_sloted == 20:
                anti_ban_sleep = random.randint(300,900)
                print(f"i am going to sleep for: {anti_ban_sleep//60}")
                await message.channel.send(f"i am going to sleep for: {anti_ban_sleep//60}")
                times_sloted = 0
                await asyncio.sleep(anti_ban_sleep)

            # Random chance to send extra commands
            if random.random() < 0.8:  # 80% chance
                extra_command = random.choice(["owo cf 1", "owoh", "owob", "owo b", "owo cf 2", "owocf 3", "owo h","owocash", "owo cash","owo pray","owo pray"])
                await message.channel.send(extra_command)
                await asyncio.sleep(random.uniform(1, 3))  # Small delay after extra command

        except Exception as e:
            print(f"Error in autoowoslots: {e}")
            error_owo = True
            break
            
            
async def handle_selfpurge(message, self):
    if not message.author == self.user or not ALLOW_LIST:
        return
    try:
        limit = int(message.content.split(" ", 1)[1]) + 1
    except (IndexError, ValueError):
        await message.channel.send("Usage: ,selfpurge <number>")
        return

    deleted_count = -1

    if isinstance(message.channel, discord.DMChannel):
        # DMs: Delete one by one (slow, no bulk delete)
        async for msg in message.channel.history(limit=limit):
            if msg.author == self.user:
                await msg.delete()
                deleted_count += 1
    else:
        # Servers: Bulk delete in chunks of 100
        while limit > 0:
            batch_size = min(100, limit)
            deleted = await message.channel.purge(limit=batch_size, check=lambda msg: msg.author == self.user, )

            if not deleted:
                break  # Stop if no more messages found

            deleted_count += len(deleted)
            limit -= len(deleted)

    await message.channel.send(f"Deleted {deleted_count} messages!", delete_after=3)              


async def handle_purge(message, self):
    if not message.author == self.user or not ALLOW_LIST:
        return
    try:
        limit = int(message.content.split(" ", 1)[1]) + 1
    except (IndexError, ValueError):
        await message.channel.send("Usage: ,selfpurge <number>")
        return

    deleted_count = -1

    if isinstance(message.channel, discord.DMChannel):
        # DMs: Delete one by one (slow, no bulk delete)
        async for msg in message.channel.history(limit=limit):
            if True:
                await msg.delete()
                deleted_count += 1
    else:
        # Servers: Bulk delete in chunks of 100
        while limit > 0:
            batch_size = min(100, limit)
            deleted = await message.channel.purge(limit=batch_size)

            if not deleted:
                break  # Stop if no more messages found

            deleted_count += len(deleted)
            limit -= len(deleted)

    await message.channel.send(f"Deleted {deleted_count} messages!", delete_after=3)                      
                        

async def handle_joinvc(message, self):
	channel_id = int(message.content.split(" ", 1)[1])
	channel = self.get_channel(channel_id)
	if isinstance(channel, discord.VoiceChannel):
		await self.join_vc(channel)
	else:
		await message.channel.send("Invalid VC ID.")


async def handle_leavevc(message, self):
    print(self.current_vc)
    await self.leave_vc()
    print(self.current_vc)
                                

client.run(get_token())
