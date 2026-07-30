import telebot
import random
import time
import json
import os
import threading
import re
from datetime import datetime, timedelta
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
import math
import string

# ==================== CONFIG ====================
BOT_TOKEN = "8607328002:AAFk3kfowaQe9bhfFEaD9UJg29oJ1KdfGfo"  # Thay bằng token của bạn
OWNER_IDS = [8878003413]  # Thay bằng ID Telegram của bạn
ADMIN_IDS = []  # Thêm ID admin khác nếu có

# File dữ liệu
DATA_FILE = "bot_data.json"
CODES_FILE = "codes.json"
BACKUP_FILE = "backup_data.json"

# ==================== KHỞI TẠO BOT ====================
bot = telebot.TeleBot(BOT_TOKEN)

# ==================== HÀM LOAD/SAVE DATA ====================
def load_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return get_default_data()
    return get_default_data()

def get_default_data():
    return {
        "users": {},
        "groups": [],
        "boss": {
            "active": False,
            "hp": 0,
            "max_hp": 0,
            "name": "",
            "reward": 0,
            "attacker": {},
            "level": 0,
            "message_id": 0,
            "chat_id": 0
        },
        "event": {
            "active": False,
            "reward": 0,
            "secret_number": 0,
            "start_time": 0,
            "end_time": 0,
            "players": {},
            "message_id": 0,
            "chat_id": 0
        },
        "guilds": {},
        "black_market": {
            "items": [],
            "last_update": 0,
            "message_id": 0,
            "chat_id": 0
        },
        "maintenance": False,
        "backup_time": 0,
        "gold_hour": {
            "active": False,
            "end_time": 0,
            "multiplier": 2
        },
        "trade_limits": {}
    }

def save_data(data):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def load_codes():
    if os.path.exists(CODES_FILE):
        try:
            with open(CODES_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {}
    return {}

def save_codes(codes):
    with open(CODES_FILE, 'w', encoding='utf-8') as f:
        json.dump(codes, f, ensure_ascii=False, indent=2)

def backup_data():
    data = load_data()
    with open(BACKUP_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    data["backup_time"] = time.time()
    save_data(data)# ==================== HÀM TIỆN ÍCH ====================
def format_number(num):
    if num >= 1000000000:
        return f"{num/1000000000:.1f}T"
    elif num >= 1000000:
        return f"{num/1000000:.1f}M"
    elif num >= 1000:
        return f"{num/1000:.1f}K"
    else:
        return str(int(num))

def get_user(user_id):
    data = load_data()
    user_id = str(user_id)
    if user_id not in data["users"]:
        data["users"][user_id] = {
            "coins": 1000,
            "weapon": "🔪 Dao găm",
            "weapon_damage_min": 1,
            "weapon_damage_max": 100,
            "luck": 1.0,
            "wins": 0,
            "losses": 0,
            "last_fish": 0,
            "last_mine": 0,
            "last_shipper": 0,
            "last_sni": 0,
            "last_timkho": 0,
            "last_quay": 0,
            "luck_buff_level": 0,
            "guild": None,
            "achievements": [],
            "boss_kills": 0,
            "boss_level_kills": {1: 0, 2: 0, 3: 0, 4: 0},
            "total_damage": 0,
            "pvp_wins": 0,
            "pvp_losses": 0,
            "trade_count": 0,
            "last_trade_reset": 0,
            "test_weapon_end": 0,
            "backup_weapon": None,
            "backup_damage_min": 0,
            "backup_damage_max": 0,
            "weapons_owned": ["🔪 Dao găm"],
            "event_guesses": 0,
            "pvp_challenge": None
        }
        save_data(data)
    return data["users"][user_id]

def update_user(user_id, key, value):
    data = load_data()
    user_id = str(user_id)
    if user_id not in data["users"]:
        get_user(user_id)
    data["users"][user_id][key] = value
    save_data(data)

def is_owner(user_id):
    return str(user_id) in [str(oid) for oid in OWNER_IDS]

def is_admin(user_id):
    return is_owner(user_id) or str(user_id) in [str(aid) for aid in ADMIN_IDS]

def is_group_allowed(group_id):
    data = load_data()
    return str(group_id) in data["groups"] or is_admin(group_id)

def get_rank(user_id):
    user = get_user(user_id)
    coins = user["coins"]
    boss_kills = user["boss_kills"]
    win_rate = (user["wins"] / (user["wins"] + user["losses"]) * 10) if (user["wins"] + user["losses"]) > 0 else 0
    
    points = (coins / 1000) + (boss_kills * 1000) + win_rate
    
    if points >= 5000000:
        return {"name": "Huyền Thoại", "icon": "🌟"}
    elif points >= 1000000:
        return {"name": "Kim Cương", "icon": "👑"}
    elif points >= 200000:
        return {"name": "Bạch Kim", "icon": "💎"}
    elif points >= 50000:
        return {"name": "Vàng", "icon": "🥇"}
    elif points >= 10000:
        return {"name": "Bạc", "icon": "🥈"}
    else:
        return {"name": "Đồng", "icon": "🥉"}

def get_cooldown(user_id, action):
    user = get_user(user_id)
    buff_level = user.get("luck_buff_level", 0)
    
    cooldowns = {
        "ca": 30,
        "mo": 60,
        "ship": 60,
        "sni": 120,
        "timkho": 1800,
        "quay": 86400
    }
    
    base = cooldowns.get(action, 30)
    reductions = {0: 0, 1: 0.01, 2: 0.25, 3: 0.5, 4: 0.75}
    reduction = reductions.get(buff_level, 0)
    
    return base * (1 - reduction)

def check_test_weapon(user_id):
    user = get_user(user_id)
    if user.get("test_weapon_end", 0) > 0 and time.time() > user["test_weapon_end"]:
        if user.get("backup_weapon"):
            user["weapon"] = user["backup_weapon"]
            user["weapon_damage_min"] = user.get("backup_damage_min", 1)
            user["weapon_damage_max"] = user.get("backup_damage_max", 100)
            user["backup_weapon"] = None
            user["backup_damage_min"] = 0
            user["backup_damage_max"] = 0
            user["test_weapon_end"] = 0
            update_user(user_id, "weapon", user["weapon"])
            update_user(user_id, "weapon_damage_min", user["weapon_damage_min"])
            update_user(user_id, "weapon_damage_max", user["weapon_damage_max"])
            update_user(user_id, "backup_weapon", None)
            update_user(user_id, "backup_damage_min", 0)
            update_user(user_id, "backup_damage_max", 0)
            update_user(user_id, "test_weapon_end", 0)
            return True
    return False

def check_achievements(user_id, chat_id):
    user = get_user(user_id)
    achievements = user.get("achievements", [])
    new_achievements = []
    
    if user["wins"] >= 100 and "🏅 Thắng 100 ván Tài Xỉu" not in achievements:
        new_achievements.append("🏅 Thắng 100 ván Tài Xỉu")
    if user["wins"] >= 500 and "🏅 Thắng 500 ván Tài Xỉu" not in achievements:
        new_achievements.append("🏅 Thắng 500 ván Tài Xỉu")
    if user["coins"] >= 1000000 and "💰 Nhà giàu tập sự" not in achievements:
        new_achievements.append("💰 Nhà giàu tập sự")
    if user["coins"] >= 10000000 and "💰 Đại gia phố" not in achievements:
        new_achievements.append("💰 Đại gia phố")
    if user["coins"] >= 100000000 and "💰 Đại gia thành phố" not in achievements:
        new_achievements.append("💰 Đại gia thành phố")
    if user["coins"] >= 366000000 and "💎 Đại gia vũ trụ" not in achievements:
        new_achievements.append("💎 Đại gia vũ trụ")
    if user["boss_kills"] >= 5 and "⚔️ Thợ săn tập sự" not in achievements:
        new_achievements.append("⚔️ Thợ săn tập sự")
    if user["boss_kills"] >= 20 and "⚔️ Thợ săn chuyên nghiệp" not in achievements:
        new_achievements.append("⚔️ Thợ săn chuyên nghiệp")
    if user["boss_kills"] >= 50 and "⚔️ Thợ săn huyền thoại" not in achievements:
        new_achievements.append("⚔️ Thợ săn huyền thoại")
    if user["boss_level_kills"].get(4, 0) >= 36 and "⚔️ Thách Đấu" not in achievements:
        new_achievements.append("⚔️ Thách Đấu")
    if "⚔️ Kiếm Rồng" in user.get("weapons_owned", []) and "🔥 Người luyện rồng" not in achievements:
        new_achievements.append("🔥 Người luyện rồng")
    if "🗡️ Thanh Gươm Huyền Thoại" in user.get("weapons_owned", []) and "⚡ Truyền nhân huyền thoại" not in achievements:
        new_achievements.append("⚡ Truyền nhân huyền thoại")
    if "🗿 Dân Chủ" in user.get("weapons_owned", []) and "🗿 Nhà cách mạng" not in achievements:
        new_achievements.append("🗿 Nhà cách mạng")
    
    if new_achievements:
        for ach in new_achievements:
            achievements.append(ach)
        update_user(user_id, "achievements", achievements)
        
        rank = get_rank(user_id)
        msg = f"{rank['icon']} [{rank['name']}] {user_id}\n"
        msg += "🏆 CHÚC MỪNG!\n✅ Đã đạt thành tích mới:\n"
        for ach in new_achievements:
            msg += f"✨ {ach}\n"
        
        try:
            bot.send_message(chat_id, msg)
        except:
            pass# ==================== LỆNH GAME ====================

# /tx - Tài Xỉu
@bot.message_handler(commands=['tx'])
def tx_command(message):
    if not is_group_allowed(message.chat.id) and message.chat.type != "private":
        bot.reply_to(message, "❌ Nhóm chưa được duyệt để sử dụng bot!")
        return
    
    data = load_data()
    if data.get("maintenance", False) and not is_admin(message.from_user.id):
        bot.reply_to(message, "🔧 Bot đang bảo trì, vui lòng quay lại sau!")
        return
    
    try:
        check_test_weapon(message.from_user.id)
        args = message.text.split()
        if len(args) != 3:
            bot.reply_to(message, "⚠️ Sai cú pháp!\n/tx <t/x> <số/all>")
            return
        
        choice = args[1].lower()
        bet_type = args[2]
        user = get_user(message.from_user.id)
        current_coins = user["coins"]
        
        if bet_type.lower() == "all":
            bet = current_coins
        else:
            bet = int(bet_type)
        
        if bet <= 0:
            bot.reply_to(message, "⚠️ Số coin phải lớn hơn 0!")
            return
        
        if bet > current_coins:
            bot.reply_to(message, f"⚠️ Bạn chỉ có {format_number(current_coins)} coin!")
            return
        
        dice1 = random.randint(1, 6)
        dice2 = random.randint(1, 6)
        total = dice1 + dice2
        result = "tai" if total >= 11 else "xiu"
        
        win = (choice == result)
        rank = get_rank(message.from_user.id)
        
        gold_hour = data.get("gold_hour", {})
        multiplier = gold_hour.get("multiplier", 1) if gold_hour.get("active", False) and time.time() < gold_hour.get("end_time", 0) else 1
        
        if win:
            win_amount = int(bet * 1.95 * user["luck"] * multiplier)
            new_coins = current_coins + win_amount
            user["wins"] += 1
            msg = f"{rank['icon']} [{rank['name']}] {message.from_user.first_name}\n🎉 BẠN ĐÃ THẮNG!\n🎲 {dice1} + {dice2} = {total} => {result.upper()}\n💰 Nhận: {format_number(win_amount)} coin"
            if multiplier > 1:
                msg += f" (x{multiplier} giờ vàng)"
        else:
            new_coins = current_coins - bet
            user["losses"] += 1
            msg = f"{rank['icon']} [{rank['name']}] {message.from_user.first_name}\n😢 BẠN ĐÃ THUA!\n🎲 {dice1} + {dice2} = {total} => {result.upper()}\n💸 Mất: {format_number(bet)} coin"
        
        update_user(message.from_user.id, "coins", new_coins)
        update_user(message.from_user.id, "wins", user["wins"])
        update_user(message.from_user.id, "losses", user["losses"])
        
        msg += f"\n📊 Số dư: {format_number(new_coins)} coin"
        bot.reply_to(message, msg)
        check_achievements(message.from_user.id, message.chat.id)
        
    except ValueError:
        bot.reply_to(message, "⚠️ Vui lòng nhập số coin hợp lệ!")
    except Exception as e:
        bot.reply_to(message, f"❌ Lỗi: {str(e)}")

# /nh - Nổ Hũ
@bot.message_handler(commands=['nh'])
def nh_command(message):
    if not is_group_allowed(message.chat.id) and message.chat.type != "private":
        bot.reply_to(message, "❌ Nhóm chưa được duyệt để sử dụng bot!")
        return
    
    data = load_data()
    if data.get("maintenance", False) and not is_admin(message.from_user.id):
        bot.reply_to(message, "🔧 Bot đang bảo trì, vui lòng quay lại sau!")
        return
    
    try:
        check_test_weapon(message.from_user.id)
        args = message.text.split()
        if len(args) != 2:
            bot.reply_to(message, "⚠️ Sai cú pháp!\n/nh <coin/all>")
            return
        
        bet_type = args[1]
        user = get_user(message.from_user.id)
        current_coins = user["coins"]
        
        if bet_type.lower() == "all":
            bet = current_coins
        else:
            bet = int(bet_type)
        
        if bet <= 0:
            bot.reply_to(message, "⚠️ Số coin phải lớn hơn 0!")
            return
        
        if bet > current_coins:
            bot.reply_to(message, f"⚠️ Bạn chỉ có {format_number(current_coins)} coin!")
            return
        
        jackpot = random.randint(1, 100)
        reward = 0
        rank = get_rank(message.from_user.id)
        
        gold_hour = data.get("gold_hour", {})
        multiplier = gold_hour.get("multiplier", 1) if gold_hour.get("active", False) and time.time() < gold_hour.get("end_time", 0) else 1
        
        msg = f"{rank['icon']} [{rank['name']}] {message.from_user.first_name}\n🎰 NỔ HŨ:\n"
        
        if jackpot <= 5:
            reward = bet * 10 * multiplier
            msg += "🌟 TRÚNG JACKPOT! x10\n"
        elif jackpot <= 15:
            reward = bet * 5 * multiplier
            msg += "🎉 TRÚNG LỚN! x5\n"
        elif jackpot <= 35:
            reward = bet * 2 * multiplier
            msg += "🎊 TRÚNG VỪA! x2\n"
        elif jackpot <= 60:
            reward = bet * multiplier
            msg += "🎯 TRÚNG NHỎ! x1\n"
        else:
            reward = 0
            msg += "😢 KHÔNG TRÚNG\n"
        
        if reward > 0:
            new_coins = current_coins + reward
            user["wins"] += 1
            msg += f"💰 Thưởng: {format_number(reward)} coin"
            if multiplier > 1:
                msg += f" (x{multiplier} giờ vàng)"
        else:
            new_coins = current_coins - bet
            user["losses"] += 1
            msg += f"💸 Mất: {format_number(bet)} coin"
        
        update_user(message.from_user.id, "coins", new_coins)
        update_user(message.from_user.id, "wins", user["wins"])
        update_user(message.from_user.id, "losses", user["losses"])
        
        msg += f"\n📊 Số dư: {format_number(new_coins)} coin"
        bot.reply_to(message, msg)
        check_achievements(message.from_user.id, message.chat.id)
        
    except ValueError:
        bot.reply_to(message, "⚠️ Vui lòng nhập số coin hợp lệ!")
    except Exception as e:
        bot.reply_to(message, f"❌ Lỗi: {str(e)}")

# /xx - Xúc Xắc
@bot.message_handler(commands=['xx'])
def xx_command(message):
    if not is_group_allowed(message.chat.id) and message.chat.type != "private":
        bot.reply_to(message, "❌ Nhóm chưa được duyệt để sử dụng bot!")
        return
    
    data = load_data()
    if data.get("maintenance", False) and not is_admin(message.from_user.id):
        bot.reply_to(message, "🔧 Bot đang bảo trì, vui lòng quay lại sau!")
        return
    
    try:
        check_test_weapon(message.from_user.id)
        args = message.text.split()
        if len(args) != 3:
            bot.reply_to(message, "⚠️ Sai cú pháp!\n/xx <1-6> <coin/all>")
            return
        
        guess = int(args[1])
        bet_type = args[2]
        
        if guess < 1 or guess > 6:
            bot.reply_to(message, "⚠️ Chọn số từ 1-6!")
            return
        
        user = get_user(message.from_user.id)
        current_coins = user["coins"]
        
        if bet_type.lower() == "all":
            bet = current_coins
        else:
            bet = int(bet_type)
        
        if bet <= 0:
            bot.reply_to(message, "⚠️ Số coin phải lớn hơn 0!")
            return
        
        if bet > current_coins:
            bot.reply_to(message, f"⚠️ Bạn chỉ có {format_number(current_coins)} coin!")
            return
        
        dice = random.randint(1, 6)
        win = (dice == guess)
        rank = get_rank(message.from_user.id)
        
        data = load_data()
        gold_hour = data.get("gold_hour", {})
        multiplier = gold_hour.get("multiplier", 1) if gold_hour.get("active", False) and time.time() < gold_hour.get("end_time", 0) else 1
        
        msg = f"{rank['icon']} [{rank['name']}] {message.from_user.first_name}\n"
        
        if win:
            win_amount = int(bet * 6 * user["luck"] * multiplier)
            new_coins = current_coins + win_amount
            user["wins"] += 1
            msg += f"🎉 ĐOÁN TRÚNG!\n🎲 Xúc xắc: {dice}\n💰 Nhận: {format_number(win_amount)} coin"
            if multiplier > 1:
                msg += f" (x{multiplier} giờ vàng)"
        else:
            new_coins = current_coins - bet
            user["losses"] += 1
            msg += f"😢 ĐOÁN SAI!\n🎲 Xúc xắc: {dice}\n💸 Mất: {format_number(bet)} coin"
        
        update_user(message.from_user.id, "coins", new_coins)
        update_user(message.from_user.id, "wins", user["wins"])
        update_user(message.from_user.id, "losses", user["losses"])
        
        msg += f"\n📊 Số dư: {format_number(new_coins)} coin"
        bot.reply_to(message, msg)
        check_achievements(message.from_user.id, message.chat.id)
        
    except ValueError:
        bot.reply_to(message, "⚠️ Vui lòng nhập số coin hợp lệ!")
    except Exception as e:
        bot.reply_to(message, f"❌ Lỗi: {str(e)}")

# ==================== LỆNH COOLDOWN ====================

def handle_cooldown_command(message, action, min_reward, max_reward, emoji, action_name):
    if not is_group_allowed(message.chat.id) and message.chat.type != "private":
        bot.reply_to(message, "❌ Nhóm chưa được duyệt để sử dụng bot!")
        return
    
    data = load_data()
    if data.get("maintenance", False) and not is_admin(message.from_user.id):
        bot.reply_to(message, "🔧 Bot đang bảo trì, vui lòng quay lại sau!")
        return
    
    check_test_weapon(message.from_user.id)
    user = get_user(message.from_user.id)
    last_action = user.get(f"last_{action}", 0)
    cooldown = get_cooldown(message.from_user.id, action)
    
    if time.time() - last_action < cooldown:
        wait = int(cooldown - (time.time() - last_action))
        bot.reply_to(message, f"⏳ Vui lòng đợi {wait}s để {action_name} tiếp!")
        return
    
    reward = random.randint(min_reward, max_reward)
    luck_multiplier = user.get("luck", 1.0)
    earned = int(reward * luck_multiplier)
    new_coins = user["coins"] + earned
    
    rank = get_rank(message.from_user.id)
    update_user(message.from_user.id, "coins", new_coins)
    update_user(message.from_user.id, f"last_{action}", time.time())
    
    items = {
        "ca": ["🐟 Cá vàng", "🐠 Cá hồi", "🐡 Cá nóc", "🦈 Cá mập", "🐙 Bạch tuộc", "🦐 Tôm hùm"],
        "mo": ["💎 Kim cương", "🪙 Vàng", "⚱️ Bạc", "🧱 Đá quý", "⚪ Ngọc trai"],
        "ship": ["🏙️ Nội thành", "🛣️ Ngoại ô", "🏞️ Miền núi", "🏖️ Ven biển"],
        "sni": ["🎯 Mục tiêu số 1", "🎯 Mục tiêu số 2", "🎯 Mục tiêu số 3", "🎯 Mục tiêu số 4"],
        "timkho": ["💰 Kho báu cổ", "💎 Ngọc quý", "⚱️ Bảo vật"]
    }
    
    item = random.choice(items.get(action, ["🎁 Quà"]))
    
    msg = f"{rank['icon']} [{rank['name']}] {message.from_user.first_name}\n"
    msg += f"{emoji} {action_name} {item}!\n"
    msg += f"💰 Nhận: {format_number(earned)} coin\n"
    msg += f"📊 Số dư: {format_number(new_coins)} coin"
    
    if user.get("luck_buff_level", 0) > 0:
        msg += f"\n🍀 Buff x{1 + (user['luck_buff_level'] * 0.25)}"
    
    bot.reply_to(message, msg)

@bot.message_handler(commands=['ca'])
def ca_command(message):
    handle_cooldown_command(message, 'ca', 50, 500, '🎣', 'câu cá')

@bot.message_handler(commands=['mo'])
def mo_command(message):
    handle_cooldown_command(message, 'mo', 100, 800, '⛏️', 'đào mỏ')

@bot.message_handler(commands=['ship'])
def ship_command(message):
    handle_cooldown_command(message, 'ship', 150, 600, '🚚', 'chạy xe')

@bot.message_handler(commands=['sni'])
def sni_command(message):
    handle_cooldown_command(message, 'sni', 300, 1200, '🚀', 'phóng tên lửa')

# ==================== TÌM KHO BÁU ====================

@bot.message_handler(commands=['timkho'])
def timkho_command(message):
    if not is_group_allowed(message.chat.id) and message.chat.type != "private":
        bot.reply_to(message, "❌ Nhóm chưa được duyệt để sử dụng bot!")
        return
    
    data = load_data()
    if data.get("maintenance", False) and not is_admin(message.from_user.id):
        bot.reply_to(message, "🔧 Bot đang bảo trì, vui lòng quay lại sau!")
        return
    
    check_test_weapon(message.from_user.id)
    user = get_user(message.from_user.id)
    
    last_timkho = user.get("last_timkho", 0)
    cooldown = get_cooldown(message.from_user.id, "timkho")
    
    if time.time() - last_timkho < cooldown:
        wait = int(cooldown - (time.time() - last_timkho))
        bot.reply_to(message, f"⏳ Vui lòng đợi {wait}s để tìm kho báu tiếp!")
        return
    
    rank = get_rank(message.from_user.id)
    msg = f"{rank['icon']} [{rank['name']}] {message.from_user.first_name}\n"
    msg += "🏴‍☠️ Đang tìm kho báu...\n🔍 Đào bới...\n\n"
    
    find_chance = random.randint(1, 100)
    
    if find_chance <= 60:
        reward = random.randint(1000000, 67000000)
        luck_multiplier = user.get("luck", 1.0)
        earned = int(reward * luck_multiplier)
        
        new_coins = user["coins"] + earned
        update_user(message.from_user.id, "coins", new_coins)
        update_user(message.from_user.id, "last_timkho", time.time())
        
        msg += f"🎉 TÌM THẤY KHO BÁU!\n💰 Nhận: {format_number(earned)} coin\n📊 Số dư: {format_number(new_coins)} coin"
        
        if user.get("luck_buff_level", 0) > 0:
            msg += f"\n🍀 Buff x{1 + (user['luck_buff_level'] * 0.25)}"
        
        special = random.randint(1, 10000)
        if special <= 100 and user.get("luck_buff_level", 0) < 1:
            update_user(message.from_user.id, "luck_buff_level", 1)
            msg += "\n🎁 Tìm thấy BUFF CẤP 1! (Giảm 1% cooldown)"
        elif special <= 50 and user.get("luck_buff_level", 0) < 2:
            update_user(message.from_user.id, "luck_buff_level", 2)
            msg += "\n🎁 Tìm thấy BUFF CẤP 2! (Giảm 25% cooldown)"
        elif special <= 10 and user.get("weapon") != "⚔️ Kiếm Rồng":
            update_user(message.from_user.id, "weapon", "⚔️ Kiếm Rồng")
            update_user(message.from_user.id, "weapon_damage_min", 200)
            update_user(message.from_user.id, "weapon_damage_max", 500)
            weapons = user.get("weapons_owned", [])
            if "⚔️ Kiếm Rồng" not in weapons:
                weapons.append("⚔️ Kiếm Rồng")
                update_user(message.from_user.id, "weapons_owned", weapons)
            msg += "\n🎁 Tìm thấy VŨ KHÍ: ⚔️ Kiếm Rồng!"
        elif special <= 1 and user.get("weapon") != "🗿 Dân Chủ":
            user = get_user(message.from_user.id)
            update_user(message.from_user.id, "backup_weapon", user.get("weapon", "🔪 Dao găm"))
            update_user(message.from_user.id, "backup_damage_min", user.get("weapon_damage_min", 1))
            update_user(message.from_user.id, "backup_damage_max", user.get("weapon_damage_max", 100))
            update_user(message.from_user.id, "weapon", "🗿 Dân Chủ")
            update_user(message.from_user.id, "weapon_damage_min", 3666)
            update_user(message.from_user.id, "weapon_damage_max", 6767)
            update_user(message.from_user.id, "test_weapon_end", time.time() + 300)
            weapons = user.get("weapons_owned", [])
            if "🗿 Dân Chủ" not in weapons:
                weapons.append("🗿 Dân Chủ")
                update_user(message.from_user.id, "weapons_owned", weapons)
            msg += "\n🎁 TÌM THẤY 🗿 DÂN CHỦ! (Thử 5 phút)"
    else:
        update_user(message.from_user.id, "last_timkho", time.time())
        msg += "😢 Không tìm thấy gì cả!\n💀 Chỉ thấy xương khô..."
    
    bot.reply_to(message, msg)

# ==================== VÒNG QUAY ====================

@bot.message_handler(commands=['quay'])
def quay_command(message):
    if not is_group_allowed(message.chat.id) and message.chat.type != "private":
        bot.reply_to(message, "❌ Nhóm chưa được duyệt để sử dụng bot!")
        return
    
    data = load_data()
    if data.get("maintenance", False) and not is_admin(message.from_user.id):
        bot.reply_to(message, "🔧 Bot đang bảo trì, vui lòng quay lại sau!")
        return
    
    check_test_weapon(message.from_user.id)
    user = get_user(message.from_user.id)
    
    last_quay = user.get("last_quay", 0)
    if time.time() - last_quay < 86400:
        wait = int(86400 - (time.time() - last_quay))
        hours = wait // 3600
        minutes = (wait % 3600) // 60
        bot.reply_to(message, f"⏳ Vui lòng đợi {hours}h {minutes}p để quay tiếp!")
        return
    
    rank = get_rank(message.from_user.id)
    reward = random.randint(100000, 100000000)
    
    special = random.randint(1, 10000)
    msg = f"{rank['icon']} [{rank['name']}] {message.from_user.first_name}\n"
    msg += "🎡 VÒNG QUAY MAY MẮN!\n"
    
    if special <= 1:
        reward = user["coins"] * 10
        msg += "🌟 JACKPOT! x10 số coin hiện tại!\n"
    elif special <= 11:
        if user.get("weapon") != "🗿 Dân Chủ":
            user = get_user(message.from_user.id)
            update_user(message.from_user.id, "backup_weapon", user.get("weapon", "🔪 Dao găm"))
            update_user(message.from_user.id, "backup_damage_min", user.get("weapon_damage_min", 1))
            update_user(message.from_user.id, "backup_damage_max", user.get("weapon_damage_max", 100))
            update_user(message.from_user.id, "weapon", "🗿 Dân Chủ")
            update_user(message.from_user.id, "weapon_damage_min", 3666)
            update_user(message.from_user.id, "weapon_damage_max", 6767)
            update_user(message.from_user.id, "test_weapon_end", time.time() + 300)
            weapons = user.get("weapons_owned", [])
            if "🗿 Dân Chủ" not in weapons:
                weapons.append("🗿 Dân Chủ")
                update_user(message.from_user.id, "weapons_owned", weapons)
            msg += "🎁 TRÚNG 🗿 DÂN CHỦ! (Thử 5 phút)\n"
    elif special <= 111:
        if user.get("luck_buff_level", 0) < 2:
            update_user(message.from_user.id, "luck_buff_level", 2)
            msg += "🍀 TRÚNG BUFF CẤP 2! (Giảm 25% cooldown)\n"
    elif special <= 211:
        if user.get("luck_buff_level", 0) < 1:
            update_user(message.from_user.id, "luck_buff_level", 1)
            msg += "🍀 TRÚNG BUFF CẤP 1! (Giảm 1% cooldown)\n"
    else:
        msg += f"💰 Nhận: {format_number(reward)} coin\n"
    
    new_coins = user["coins"] + reward
    update_user(message.from_user.id, "coins", new_coins)
    update_user(message.from_user.id, "last_quay", time.time())
    
    msg += f"📊 Số dư: {format_number(new_coins)} coin"
    bot.reply_to(message, msg)# ==================== BUFF ====================

@bot.message_handler(commands=['buff'])
def buff_command(message):
    if not is_group_allowed(message.chat.id) and message.chat.type != "private":
        bot.reply_to(message, "❌ Nhóm chưa được duyệt để sử dụng bot!")
        return
    
    data = load_data()
    if data.get("maintenance", False) and not is_admin(message.from_user.id):
        bot.reply_to(message, "🔧 Bot đang bảo trì, vui lòng quay lại sau!")
        return
    
    user = get_user(message.from_user.id)
    current_level = user.get("luck_buff_level", 0)
    rank = get_rank(message.from_user.id)
    
    buffs = {
        1: {"name": "Cấp 1", "cost": 100, "reduction": "1%"},
        2: {"name": "Cấp 2", "cost": 1000000, "reduction": "25%"},
        3: {"name": "Cấp 3", "cost": 10000000, "reduction": "50%"},
        4: {"name": "Cấp 4", "cost": 100000000, "reduction": "75%"}
    }
    
    msg = f"{rank['icon']} [{rank['name']}] {message.from_user.first_name}\n"
    msg += "🍀 CỬA HÀNG BUFF MAY MẮN\n"
    msg += "═" * 30 + "\n\n"
    msg += f"🔰 Buff hiện tại: Cấp {current_level}\n"
    msg += f"⏱️ Giảm cooldown: {buffs.get(current_level, {}).get('reduction', '0%')}\n\n"
    
    keyboard = InlineKeyboardMarkup(row_width=2)
    for level, info in buffs.items():
        if level <= current_level:
            status = "✅ Đã sở hữu"
        else:
            status = f"💰 {format_number(info['cost'])} coin"
        keyboard.add(InlineKeyboardButton(
            f"Cấp {level} - {info['reduction']} ({status})",
            callback_data=f"buy_buff_{level}"
        ))
    
    keyboard.add(InlineKeyboardButton("❌ Đóng", callback_data="close_menu"))
    bot.reply_to(message, msg, reply_markup=keyboard)

@bot.callback_query_handler(func=lambda call: call.data.startswith('buy_buff_'))
def buy_buff_callback(call):
    level = int(call.data.split('_')[2])
    user = get_user(call.from_user.id)
    current_level = user.get("luck_buff_level", 0)
    
    if level <= current_level:
        bot.answer_callback_query(call.id, "✅ Bạn đã sở hữu buff này!")
        return
    
    buffs = {1: {"cost": 100}, 2: {"cost": 1000000}, 3: {"cost": 10000000}, 4: {"cost": 100000000}}
    cost = buffs[level]["cost"]
    
    if user["coins"] < cost:
        bot.answer_callback_query(call.id, f"❌ Bạn cần {format_number(cost)} coin!")
        return
    
    keyboard = InlineKeyboardMarkup(row_width=2)
    keyboard.add(
        InlineKeyboardButton("✅ Đồng ý", callback_data=f"confirm_buff_{level}"),
        InlineKeyboardButton("❌ Hủy", callback_data="close_menu")
    )
    bot.edit_message_text(
        f"⚠️ Bạn có chắc muốn mua Buff Cấp {level} với giá {format_number(cost)} coin?",
        call.message.chat.id,
        call.message.message_id,
        reply_markup=keyboard
    )

@bot.callback_query_handler(func=lambda call: call.data.startswith('confirm_buff_'))
def confirm_buff_callback(call):
    level = int(call.data.split('_')[2])
    user = get_user(call.from_user.id)
    buffs = {1: {"cost": 100}, 2: {"cost": 1000000}, 3: {"cost": 10000000}, 4: {"cost": 100000000}}
    cost = buffs[level]["cost"]
    
    if user["coins"] < cost:
        bot.answer_callback_query(call.id, "❌ Không đủ coin!")
        return
    
    new_coins = user["coins"] - cost
    update_user(call.from_user.id, "coins", new_coins)
    update_user(call.from_user.id, "luck_buff_level", level)
    
    bot.edit_message_text(
        f"✅ Mua Buff Cấp {level} thành công!\n💰 Còn: {format_number(new_coins)} coin",
        call.message.chat.id,
        call.message.message_id
    )
    bot.answer_callback_query(call.id, "✅ Mua thành công!")

# ==================== SHOP VŨ KHÍ ====================

@bot.message_handler(commands=['shop'])
def shop_command(message):
    if not is_group_allowed(message.chat.id) and message.chat.type != "private":
        bot.reply_to(message, "❌ Nhóm chưa được duyệt để sử dụng bot!")
        return
    
    data = load_data()
    if data.get("maintenance", False) and not is_admin(message.from_user.id):
        bot.reply_to(message, "🔧 Bot đang bảo trì, vui lòng quay lại sau!")
        return
    
    user = get_user(message.from_user.id)
    current_weapon = user.get("weapon", "🔪 Dao găm")
    rank = get_rank(message.from_user.id)
    
    weapons = {
        1: {"name": "🔪 Dao găm", "cost": 0, "damage": "1-100", "desc": "Vũ khí cơ bản"},
        2: {"name": "⚔️ Kiếm Rồng", "cost": 1000000, "damage": "200-500", "desc": "Sức mạnh của rồng"},
        3: {"name": "🗡️ Thanh Gươm Huyền Thoại", "cost": 10000000, "damage": "800-1500", "desc": "Vũ khí huyền thoại"},
        4: {"name": "🗿 Dân Chủ", "cost": 100000000, "damage": "3666-6767", "desc": "Sức mạnh của nhân dân"}
    }
    
    msg = f"{rank['icon']} [{rank['name']}] {message.from_user.first_name}\n"
    msg += "🏪 CỬA HÀNG VŨ KHÍ\n═" * 30 + "\n"
    msg += f"⚔️ Đang dùng: {current_weapon}\n\n"
    
    keyboard = InlineKeyboardMarkup(row_width=2)
    for id, weapon in weapons.items():
        if weapon["name"] == current_weapon:
            status = "✅ Đang dùng"
        else:
            status = f"💰 {format_number(weapon['cost'])}"
        keyboard.add(InlineKeyboardButton(
            f"{weapon['name']} - {weapon['damage']} ({status})",
            callback_data=f"buy_weapon_{id}"
        ))
    
    keyboard.add(InlineKeyboardButton("❌ Đóng", callback_data="close_menu"))
    bot.reply_to(message, msg, reply_markup=keyboard)

@bot.callback_query_handler(func=lambda call: call.data.startswith('buy_weapon_'))
def buy_weapon_callback(call):
    weapon_id = int(call.data.split('_')[2])
    user = get_user(call.from_user.id)
    
    weapons = {
        1: {"name": "🔪 Dao găm", "cost": 0, "damage_min": 1, "damage_max": 100},
        2: {"name": "⚔️ Kiếm Rồng", "cost": 1000000, "damage_min": 200, "damage_max": 500},
        3: {"name": "🗡️ Thanh Gươm Huyền Thoại", "cost": 10000000, "damage_min": 800, "damage_max": 1500},
        4: {"name": "🗿 Dân Chủ", "cost": 100000000, "damage_min": 3666, "damage_max": 6767}
    }
    
    weapon = weapons[weapon_id]
    current_weapon = user.get("weapon", "🔪 Dao găm")
    
    if weapon["name"] == current_weapon:
        bot.answer_callback_query(call.id, "✅ Bạn đang dùng vũ khí này!")
        return
    
    if user["coins"] < weapon["cost"]:
        bot.answer_callback_query(call.id, f"❌ Cần {format_number(weapon['cost'])} coin!")
        return
    
    if weapon_id == 1:
        update_user(call.from_user.id, "weapon", weapon["name"])
        update_user(call.from_user.id, "weapon_damage_min", weapon["damage_min"])
        update_user(call.from_user.id, "weapon_damage_max", weapon["damage_max"])
        bot.edit_message_text(
            f"✅ Đã chọn {weapon['name']}!\n⚔️ Sát thương: {weapon['damage_min']}-{weapon['damage_max']}",
            call.message.chat.id,
            call.message.message_id
        )
        bot.answer_callback_query(call.id, "✅ Đã đổi vũ khí!")
        return
    
    keyboard = InlineKeyboardMarkup(row_width=2)
    keyboard.add(
        InlineKeyboardButton("✅ Đồng ý", callback_data=f"confirm_weapon_{weapon_id}"),
        InlineKeyboardButton("❌ Hủy", callback_data="close_menu")
    )
    bot.edit_message_text(
        f"⚠️ Bạn có chắc muốn mua {weapon['name']} với giá {format_number(weapon['cost'])} coin?",
        call.message.chat.id,
        call.message.message_id,
        reply_markup=keyboard
    )

@bot.callback_query_handler(func=lambda call: call.data.startswith('confirm_weapon_'))
def confirm_weapon_callback(call):
    weapon_id = int(call.data.split('_')[2])
    user = get_user(call.from_user.id)
    
    weapons = {
        2: {"name": "⚔️ Kiếm Rồng", "cost": 1000000, "damage_min": 200, "damage_max": 500},
        3: {"name": "🗡️ Thanh Gươm Huyền Thoại", "cost": 10000000, "damage_min": 800, "damage_max": 1500},
        4: {"name": "🗿 Dân Chủ", "cost": 100000000, "damage_min": 3666, "damage_max": 6767}
    }
    
    weapon = weapons[weapon_id]
    
    if user["coins"] < weapon["cost"]:
        bot.answer_callback_query(call.id, "❌ Không đủ coin!")
        return
    
    new_coins = user["coins"] - weapon["cost"]
    update_user(call.from_user.id, "coins", new_coins)
    update_user(call.from_user.id, "weapon", weapon["name"])
    update_user(call.from_user.id, "weapon_damage_min", weapon["damage_min"])
    update_user(call.from_user.id, "weapon_damage_max", weapon["damage_max"])
    
    weapons_owned = user.get("weapons_owned", [])
    if weapon["name"] not in weapons_owned:
        weapons_owned.append(weapon["name"])
        update_user(call.from_user.id, "weapons_owned", weapons_owned)
    
    bot.edit_message_text(
        f"✅ Mua {weapon['name']} thành công!\n⚔️ Sát thương: {weapon['damage_min']}-{weapon['damage_max']}\n💰 Còn: {format_number(new_coins)} coin",
        call.message.chat.id,
        call.message.message_id
    )
    bot.answer_callback_query(call.id, "✅ Mua thành công!")
    check_achievements(call.from_user.id, call.message.chat.id)

# ==================== BOSS ====================

@bot.message_handler(commands=['boss'])
def boss_command(message):
    if not is_group_allowed(message.chat.id) and message.chat.type != "private":
        bot.reply_to(message, "❌ Nhóm chưa được duyệt để sử dụng bot!")
        return
    
    data = load_data()
    if data.get("maintenance", False) and not is_admin(message.from_user.id):
        bot.reply_to(message, "🔧 Bot đang bảo trì, vui lòng quay lại sau!")
        return
    
    if data["boss"]["active"]:
        bot.reply_to(message, "⚠️ Đã có Boss đang hoạt động!")
        return
    
    keyboard = InlineKeyboardMarkup(row_width=2)
    keyboard.add(
        InlineKeyboardButton("👾 Boss Cấp 1 (500-1000 HP)", callback_data="boss_1"),
        InlineKeyboardButton("👾 Boss Cấp 2 (5000-10000 HP)", callback_data="boss_2"),
        InlineKeyboardButton("👾 Boss Cấp 3 (20000-50000 HP)", callback_data="boss_3"),
        InlineKeyboardButton("👾 Boss Cấp 4 (100000-300000 HP)", callback_data="boss_4")
    )
    keyboard.add(InlineKeyboardButton("❌ Đóng", callback_data="close_menu"))
    
    bot.reply_to(message, "⚔️ CHỌN CẤP ĐỘ BOSS:", reply_markup=keyboard)

@bot.callback_query_handler(func=lambda call: call.data.startswith('boss_'))
def boss_callback(call):
    level = int(call.data.split('_')[1])
    
    data = load_data()
    if data["boss"]["active"]:
        bot.answer_callback_query(call.id, "⚠️ Đã có Boss đang hoạt động!")
        return
    
    boss_data = {
        1: {"name": random.choice(["🐉 Rồng lửa", "👾 Quái vật bóng tối", "🧙 Phù thủy đen"]), 
            "hp": random.randint(500, 1000), 
            "reward": random.randint(100, 500)},
        2: {"name": random.choice(["🐺 Sói ma", "🦅 Đại bàng thần", "👹 Quỷ dữ"]), 
            "hp": random.randint(5000, 10000), 
            "reward": random.randint(500, 2000)},
        3: {"name": random.choice(["🐉 Rồng băng", "🧟 Xác sống khổng lồ", "⚡ Thần sấm"]), 
            "hp": random.randint(20000, 50000), 
            "reward": random.randint(2000, 10000)},
        4: {"name": random.choice(["👑 Vua quỷ", "🌋 Quái vật dung nham", "💀 Tử thần"]), 
            "hp": random.randint(100000, 300000), 
            "reward": random.randint(10000, 50000)}
    }
    
    boss = boss_data[level]
    data["boss"]["active"] = True
    data["boss"]["hp"] = boss["hp"]
    data["boss"]["max_hp"] = boss["hp"]
    data["boss"]["name"] = boss["name"]
    data["boss"]["reward"] = boss["reward"]
    data["boss"]["level"] = level
    data["boss"]["attacker"] = {}
    data["boss"]["chat_id"] = call.message.chat.id
    save_data(data)
    
    msg = f"⚔️ {boss['name']} (Cấp {level}) ĐÃ XUẤT HIỆN!\n"
    msg += f"❤️ HP: {boss['hp']}/{boss['hp']}\n"
    msg += f"💰 Phần thưởng: {format_number(boss['reward'])} coin\n"
    msg += "📝 Reply tin nhắn này và ghi 'đánh' để tấn công!"
    
    sent = bot.send_message(call.message.chat.id, msg)
    data = load_data()
    data["boss"]["message_id"] = sent.message_id
    save_data(data)
    
    bot.answer_callback_query(call.id, f"✅ Đã triệu hồi {boss['name']}!")

# Xử lý đánh boss
@bot.message_handler(func=lambda message: message.reply_to_message and "đánh" in message.text.lower())
def attack_boss(message):
    if not is_group_allowed(message.chat.id) and message.chat.type != "private":
        return
    
    data = load_data()
    if not data["boss"]["active"]:
        bot.reply_to(message, "⚠️ Không có Boss để đánh!")
        return
    
    if data["boss"]["chat_id"] != message.chat.id:
        return
    
    user = get_user(message.from_user.id)
    user_id = str(message.from_user.id)
    
    damage = random.randint(user["weapon_damage_min"], user["weapon_damage_max"])
    crit_chance = random.random()
    if crit_chance < 0.2:
        damage *= 2
        crit_msg = "⚡ CHÍ MẠNG! x2"
    else:
        crit_msg = ""
    
    data["boss"]["hp"] -= damage
    
    if user_id not in data["boss"]["attacker"]:
        data["boss"]["attacker"][user_id] = 0
    data["boss"]["attacker"][user_id] += damage
    
    save_data(data)
    
    rank = get_rank(message.from_user.id)
    msg = f"{rank['icon']} [{rank['name']}] {message.from_user.first_name}\n"
    msg += f"⚔️ Tấn công {data['boss']['name']}!\n"
    msg += f"💥 Gây {damage} sát thương"
    if crit_msg:
        msg += f" ({crit_msg})"
    msg += f"\n❤️ HP còn: {data['boss']['hp']}/{data['boss']['max_hp']}"
    
    bot.reply_to(message, msg)
    
    if data["boss"]["hp"] <= 0:
        boss_name = data["boss"]["name"]
        boss_reward = data["boss"]["reward"]
        attackers = data["boss"]["attacker"]
        
        if attackers:
            top_attacker = max(attackers, key=attackers.get)
            top_damage = attackers[top_attacker]
            
            top_reward = int(boss_reward * 0.7)
            rest_reward = int(boss_reward * 0.3 / len(attackers)) if len(attackers) > 1 else 0
            
            top_user = get_user(int(top_attacker))
            top_user["coins"] += top_reward
            top_user["boss_kills"] = top_user.get("boss_kills", 0) + 1
            boss_level = data["boss"]["level"]
            top_user["boss_level_kills"][boss_level] = top_user["boss_level_kills"].get(boss_level, 0) + 1
            update_user(int(top_attacker), "coins", top_user["coins"])
            update_user(int(top_attacker), "boss_kills", top_user["boss_kills"])
            update_user(int(top_attacker), "boss_level_kills", top_user["boss_level_kills"])
            
            for attacker_id in attackers:
                if attacker_id != top_attacker:
                    attacker = get_user(int(attacker_id))
                    attacker["coins"] += rest_reward
                    attacker["boss_kills"] = attacker.get("boss_kills", 0) + 1
                    attacker["boss_level_kills"][boss_level] = attacker["boss_level_kills"].get(boss_level, 0) + 1
                    update_user(int(attacker_id), "coins", attacker["coins"])
                    update_user(int(attacker_id), "boss_kills", attacker["boss_kills"])
                    update_user(int(attacker_id), "boss_level_kills", attacker["boss_level_kills"])
            
            # Kiểm tra tỉ lệ rớt Dân Chủ
            drop_rates = {1: 0.01, 2: 0.005, 3: 0.0001, 4: 0.00001}
            drop_chance = random.random()
            if drop_chance < drop_rates.get(data["boss"]["level"], 0):
                winner_id = random.choice(list(attackers.keys()))
                winner = get_user(int(winner_id))
                if winner.get("weapon") != "🗿 Dân Chủ":
                    update_user(int(winner_id), "backup_weapon", winner.get("weapon", "🔪 Dao găm"))
                    update_user(int(winner_id), "backup_damage_min", winner.get("weapon_damage_min", 1))
                    update_user(int(winner_id), "backup_damage_max", winner.get("weapon_damage_max", 100))
                    update_user(int(winner_id), "weapon", "🗿 Dân Chủ")
                    update_user(int(winner_id), "weapon_damage_min", 3666)
                    update_user(int(winner_id), "weapon_damage_max", 6767)
                    test_times = {1: 120, 2: 300, 3: 600, 4: 1800}
                    update_user(int(winner_id), "test_weapon_end", time.time() + test_times.get(data["boss"]["level"], 300))
                    weapons = winner.get("weapons_owned", [])
                    if "🗿 Dân Chủ" not in weapons:
                        weapons.append("🗿 Dân Chủ")
                        update_user(int(winner_id), "weapons_owned", weapons)
                    try:
                        bot.send_message(message.chat.id, f"🎉 CHÚC MỪNG! @{bot.get_chat(int(winner_id)).username or winner_id} đã nhận được 🗿 DÂN CHỦ để thử trong {test_times.get(data['boss']['level'], 300)//60} phút!")
                    except:
                        pass
            
            msg2 = f"🎉 {boss_name} đã bị tiêu diệt!\n"
            msg2 += f"👑 MVP: @{bot.get_chat(int(top_attacker)).username or top_attacker}\n"
            msg2 += f"💰 Top nhận: {format_number(top_reward)} coin\n"
            if rest_reward > 0:
                msg2 += f"💰 Người tham gia nhận: {format_number(rest_reward)} coin"
            
            bot.send_message(message.chat.id, msg2)
            check_achievements(int(top_attacker), message.chat.id)
        
        data = load_data()
        data["boss"]["active"] = False
        data["boss"]["hp"] = 0
        data["boss"]["max_hp"] = 0
        data["boss"]["name"] = ""
        data["boss"]["reward"] = 0
        data["boss"]["attacker"] = {}
        data["boss"]["level"] = 0
        save_data(data)

@bot.callback_query_handler(func=lambda call: call.data == "close_menu")
def close_menu_callback(call):
    bot.edit_message_text("❌ Đã đóng!", call.message.chat.id, call.message.message_id)
    bot.answer_callback_query(call.id)# ==================== TÀI KHOẢN ====================

# /tk - Thống kê
@bot.message_handler(commands=['tk'])
def tk_command(message):
    if not is_group_allowed(message.chat.id) and message.chat.type != "private":
        bot.reply_to(message, "❌ Nhóm chưa được duyệt để sử dụng bot!")
        return
    
    target_id = message.from_user.id
    if message.reply_to_message:
        target_id = message.reply_to_message.from_user.id
    elif len(message.text.split()) > 1:
        try:
            target_id = int(message.text.split()[1])
        except:
            pass
    
    user = get_user(target_id)
    rank = get_rank(target_id)
    total_games = user["wins"] + user["losses"]
    win_rate = (user["wins"] / total_games * 100) if total_games > 0 else 0
    
    msg = f"{rank['icon']} [{rank['name']}] {message.from_user.first_name}\n"
    msg += "📊 THỐNG KÊ NGƯỜI CHƠI\n═" * 30 + "\n"
    msg += f"👤 Tên: {message.from_user.first_name}\n"
    msg += f"🆔 ID: {target_id}\n\n"
    msg += f"💰 Số dư: {format_number(user['coins'])} coin\n"
    msg += f"⚔️ Vũ khí: {user.get('weapon', '🔪 Dao găm')}\n"
    msg += f"💥 Sát thương: {user.get('weapon_damage_min', 1)}-{user.get('weapon_damage_max', 100)}\n"
    msg += f"🍀 Buff cấp: {user.get('luck_buff_level', 0)}\n\n"
    msg += f"🏆 Thắng: {user['wins']}\n"
    msg += f"💔 Thua: {user['losses']}\n"
    msg += f"📈 Tỉ lệ thắng: {win_rate:.1f}%\n"
    msg += f"⚔️ Boss đã giết: {user.get('boss_kills', 0)}\n"
    msg += f"🗡️ Boss cấp 4: {user.get('boss_level_kills', {}).get(4, 0)}\n"
    msg += f"🏅 Thành tích: {len(user.get('achievements', []))}\n"
    
    if user.get("test_weapon_end", 0) > time.time():
        remaining = int(user["test_weapon_end"] - time.time())
        minutes = remaining // 60
        seconds = remaining % 60
        msg += f"\n⏰ Đang thử Dân Chủ: {minutes}p {seconds}s"
    
    bot.reply_to(message, msg)

# /top - Bảng xếp hạng
@bot.message_handler(commands=['top'])
def top_command(message):
    if not is_group_allowed(message.chat.id) and message.chat.type != "private":
        bot.reply_to(message, "❌ Nhóm chưa được duyệt để sử dụng bot!")
        return
    
    data = load_data()
    users = data["users"]
    
    sorted_users = sorted(users.items(), key=lambda x: x[1]["coins"], reverse=True)[:10]
    
    msg = "🏆 BẢNG XẾP HẠNG ĐẠI GIA\n═" * 30 + "\n"
    
    if not sorted_users:
        msg += "Chưa có dữ liệu!"
    else:
        medals = ["🥇", "🥈", "🥉", "4️⃣", "5️⃣", "6️⃣", "7️⃣", "8️⃣", "9️⃣", "🔟"]
        for i, (user_id, user_data) in enumerate(sorted_users):
            try:
                user_info = bot.get_chat(int(user_id))
                username = user_info.first_name
            except:
                username = f"User_{user_id[:8]}"
            
            rank = get_rank(int(user_id))
            msg += f"{medals[i] if i < 10 else f'{i+1}.'} {rank['icon']} {username}: {format_number(user_data['coins'])} coin\n"
    
    bot.reply_to(message, msg)

# /pay - Chuyển coin
@bot.message_handler(commands=['pay'])
def pay_command(message):
    if not is_group_allowed(message.chat.id) and message.chat.type != "private":
        bot.reply_to(message, "❌ Nhóm chưa được duyệt để sử dụng bot!")
        return
    
    try:
        args = message.text.split()
        if len(args) != 3:
            bot.reply_to(message, "⚠️ Sai cú pháp!\n/pay <@/id> <coin>")
            return
        
        target = args[1]
        amount = int(args[2])
        
        if amount <= 0:
            bot.reply_to(message, "⚠️ Số coin phải lớn hơn 0!")
            return
        
        sender = get_user(message.from_user.id)
        if sender["coins"] < amount:
            bot.reply_to(message, f"⚠️ Bạn chỉ có {format_number(sender['coins'])} coin!")
            return
        
        target_id = None
        try:
            target_id = int(target)
        except:
            for user_id in load_data()["users"]:
                try:
                    user_info = bot.get_chat(int(user_id))
                    if user_info.username and user_info.username.lower() == target.lower():
                        target_id = int(user_id)
                        break
                except:
                    pass
        
        if not target_id:
            bot.reply_to(message, "❌ Không tìm thấy người dùng!")
            return
        
        if str(target_id) == str(message.from_user.id):
            bot.reply_to(message, "⚠️ Không thể chuyển coin cho chính mình!")
            return
        
        receiver = get_user(target_id)
        sender["coins"] -= amount
        receiver["coins"] += amount
        
        update_user(message.from_user.id, "coins", sender["coins"])
        update_user(target_id, "coins", receiver["coins"])
        
        rank = get_rank(message.from_user.id)
        msg = f"{rank['icon']} [{rank['name']}] {message.from_user.first_name}\n"
        msg += f"✅ CHUYỂN COIN THÀNH CÔNG!\n"
        msg += f"💰 Số tiền: {format_number(amount)} coin\n"
        msg += f"👤 Người nhận: {target}\n"
        msg += f"💳 Số dư: {format_number(sender['coins'])} coin"
        
        bot.reply_to(message, msg)
        
    except ValueError:
        bot.reply_to(message, "⚠️ Vui lòng nhập số coin hợp lệ!")
    except Exception as e:
        bot.reply_to(message, f"❌ Lỗi: {str(e)}")

# /ruong - Thả rương
@bot.message_handler(commands=['ruong'])
def ruong_command(message):
    if not is_group_allowed(message.chat.id) and message.chat.type != "private":
        bot.reply_to(message, "❌ Nhóm chưa được duyệt để sử dụng bot!")
        return
    
    try:
        args = message.text.split()
        if len(args) != 2:
            bot.reply_to(message, "⚠️ Sai cú pháp!\n/ruong <số>")
            return
        
        amount = int(args[1])
        if amount <= 0:
            bot.reply_to(message, "⚠️ Số coin phải lớn hơn 0!")
            return
        
        user = get_user(message.from_user.id)
        if user["coins"] < amount:
            bot.reply_to(message, f"⚠️ Bạn chỉ có {format_number(user['coins'])} coin!")
            return
        
        new_coins = user["coins"] - amount
        update_user(message.from_user.id, "coins", new_coins)
        
        chest_id = f"chest_{int(time.time())}_{random.randint(1000, 9999)}"
        
        if not hasattr(bot, "chests"):
            bot.chests = {}
        bot.chests[chest_id] = {
            "amount": amount,
            "owner": message.from_user.id,
            "created": time.time(),
            "claimed": []
        }
        
        keyboard = InlineKeyboardMarkup(row_width=1)
        keyboard.add(InlineKeyboardButton("🎁 NHẬN RƯƠNG", callback_data=f"claim_chest_{chest_id}"))
        
        rank = get_rank(message.from_user.id)
        msg = f"{rank['icon']} [{rank['name']}] {message.from_user.first_name}\n"
        msg += f"📦 Đã thả rương {format_number(amount)} coin!\n"
        msg += "🎯 Nhấn nút bên dưới để nhận ngẫu nhiên!"
        
        bot.reply_to(message, msg, reply_markup=keyboard)
        
    except ValueError:
        bot.reply_to(message, "⚠️ Vui lòng nhập số coin hợp lệ!")
    except Exception as e:
        bot.reply_to(message, f"❌ Lỗi: {str(e)}")

@bot.callback_query_handler(func=lambda call: call.data.startswith('claim_chest_'))
def claim_chest_callback(call):
    chest_id = call.data.replace('claim_chest_', '')
    
    if not hasattr(bot, "chests") or chest_id not in bot.chests:
        bot.answer_callback_query(call.id, "❌ Rương đã hết hạn hoặc không tồn tại!")
        return
    
    chest = bot.chests[chest_id]
    
    if call.from_user.id == chest["owner"]:
        bot.answer_callback_query(call.id, "❌ Bạn không thể nhận rương của chính mình!")
        return
    
    if str(call.from_user.id) in chest["claimed"]:
        bot.answer_callback_query(call.id, "❌ Bạn đã nhận rương này rồi!")
        return
    
    if chest["amount"] <= 0:
        bot.answer_callback_query(call.id, "❌ Rương đã hết coin!")
        return
    
    # Random số coin từ 1 đến số coin còn lại
    reward = random.randint(1, chest["amount"])
    chest["amount"] -= reward
    chest["claimed"].append(str(call.from_user.id))
    
    user = get_user(call.from_user.id)
    new_coins = user["coins"] + reward
    update_user(call.from_user.id, "coins", new_coins)
    
    # Lưu lại chest
    bot.chests[chest_id] = chest
    
    rank = get_rank(call.from_user.id)
    msg = f"{rank['icon']} [{rank['name']}] {call.from_user.first_name}\n"
    msg += f"🎉 Nhận được {format_number(reward)} coin từ rương!\n"
    msg += f"📦 Rương còn: {format_number(chest['amount'])} coin"
    
    if chest["amount"] <= 0:
        msg += "\n❌ Rương đã hết coin!"
        del bot.chests[chest_id]
    
    bot.edit_message_text(
        f"📦 Rương {chest_id[:8]}...\n💰 Còn: {format_number(chest['amount'])} coin\n👥 Đã nhận: {len(chest['claimed'])} người",
        call.message.chat.id,
        call.message.message_id
    )
    bot.send_message(call.message.chat.id, msg)
    bot.answer_callback_query(call.id, f"✅ Nhận {format_number(reward)} coin!")

# /claim - Nhận code
@bot.message_handler(commands=['claim'])
def claim_command(message):
    if not is_group_allowed(message.chat.id) and message.chat.type != "private":
        bot.reply_to(message, "❌ Nhóm chưa được duyệt để sử dụng bot!")
        return
    
    try:
        args = message.text.split()
        if len(args) != 2:
            bot.reply_to(message, "⚠️ Sai cú pháp!\n/claim <code>")
            return
        
        code = args[1]
        codes = load_codes()
        
        if code not in codes:
            bot.reply_to(message, "❌ Mã code không hợp lệ hoặc đã hết hạn!")
            return
        
        reward = random.randint(1, codes[code])
        user = get_user(message.from_user.id)
        user["coins"] += reward
        update_user(message.from_user.id, "coins", user["coins"])
        
        del codes[code]
        save_codes(codes)
        
        rank = get_rank(message.from_user.id)
        msg = f"{rank['icon']} [{rank['name']}] {message.from_user.first_name}\n"
        msg += f"✅ Claim code successfully!\n💰 Received: {format_number(reward)} coins\n📊 Balance: {format_number(user['coins'])} coin"
        
        bot.reply_to(message, msg)
        
    except Exception as e:
        bot.reply_to(message, f"❌ Lỗi: {str(e)}")

# /menu - Xem menu
@bot.message_handler(commands=['menu'])
def menu_command(message):
    msg = """📜 DANH SÁCH TẤT CẢ LỆNH BOT
═══════════════════════

🎮 LỆNH GAME:
/tx <t/x> <số/all> - Tài Xỉu
/nh <số/all> - Nổ Hũ
/xx <1-6> <số/all> - Xúc Xắc
/ca - Câu cá
/mo - Đào mỏ
/ship - Chạy xe
/sni - Phóng tên lửa
/quay - Vòng quay may mắn
/timkho - Tìm kho báu

⚔️ TRANG BỊ & BOSS:
/shop - Cửa hàng vũ khí
/boss - Triệu hồi Boss
/thanhtich - Thành tích

🍀 BUFF:
/buff - Mua buff giảm cooldown

💰 TÀI KHOẢN:
/claim <code> - Nhận code
/ruong <số> - Thả rương
/pay <@/id> <số> - Chuyển coin
/tk - Xem thống kê
/top - Bảng xếp hạng

👑 ADMIN:
/crecode <số> - Tạo code (Owner)
/delcode <code> - Xóa code
/setcoins <@/id/all> <số> - Set coin
/allow <id> - Duyệt nhóm
/dele <id> - Gỡ quyền nhóm
/gift <id> <số> - Gift coin
/luck <id> <%> - Set tỉ lệ thắng
/unluck <id> - Reset tỉ lệ thắng
/nofi <tin> - Thông báo
/goldhour - Kích hoạt giờ vàng
/addadmin <id> - Thêm admin (Owner)
/rmadmin <id> - Xóa admin (Owner)
/maintenance on/off - Bảo trì (Owner)

═══════════════════════
📌 Tổng: 36 lệnh"""
    
    bot.reply_to(message, msg)

# ==================== ADMIN ====================

# /crecode - Tạo code (Chỉ Owner)
@bot.message_handler(commands=['crecode'])
def crecode_command(message):
    if not is_owner(message.from_user.id):
        bot.reply_to(message, "❌ Chỉ Owner mới được tạo code!")
        return
    
    try:
        args = message.text.split()
        if len(args) != 2:
            bot.reply_to(message, "⚠️ Sai cú pháp!\n/crecode <số_coin>")
            return
        
        amount = int(args[1])
        if amount <= 0:
            bot.reply_to(message, "⚠️ Số coin phải lớn hơn 0!")
            return
        
        code = ''.join(random.choices(string.digits, k=5))
        codes = load_codes()
        codes[code] = amount
        save_codes(codes)
        
        bot.reply_to(message, f"✅ Đã tạo code thành công!\n📝 Giá trị: {format_number(amount)} coin\n🔒 Code đã được lưu, hãy chia sẻ cho người bạn muốn!")
        
    except ValueError:
        bot.reply_to(message, "⚠️ Vui lòng nhập số coin hợp lệ!")
    except Exception as e:
        bot.reply_to(message, f"❌ Lỗi: {str(e)}")

# /delcode - Xóa code
@bot.message_handler(commands=['delcode'])
def delcode_command(message):
    if not is_admin(message.from_user.id):
        bot.reply_to(message, "❌ Chỉ Admin mới được xóa code!")
        return
    
    try:
        args = message.text.split()
        if len(args) != 2:
            bot.reply_to(message, "⚠️ Sai cú pháp!\n/delcode <code>")
            return
        
        code = args[1]
        codes = load_codes()
        
        if code not in codes:
            bot.reply_to(message, "❌ Code không tồn tại!")
            return
        
        del codes[code]
        save_codes(codes)
        bot.reply_to(message, f"✅ Đã xóa code: {code}")
        
    except Exception as e:
        bot.reply_to(message, f"❌ Lỗi: {str(e)}")

# /setcoins - Set coin
@bot.message_handler(commands=['setcoins'])
def setcoins_command(message):
    if not is_admin(message.from_user.id):
        bot.reply_to(message, "❌ Chỉ Admin mới được set coin!")
        return
    
    try:
        args = message.text.split()
        if len(args) != 3:
            bot.reply_to(message, "⚠️ Sai cú pháp!\n/setcoins <@/id/all> <số>")
            return
        
        target = args[1]
        amount = int(args[2])
        
        if target.lower() == "all":
            data = load_data()
            for user_id in data["users"]:
                data["users"][user_id]["coins"] = amount
            save_data(data)
            bot.reply_to(message, f"✅ Đã set {format_number(amount)} coin cho tất cả người chơi!")
            return
        
        target_id = None
        try:
            target_id = int(target)
        except:
            for user_id in load_data()["users"]:
                try:
                    user_info = bot.get_chat(int(user_id))
                    if user_info.username and user_info.username.lower() == target.lower():
                        target_id = int(user_id)
                        break
                except:
                    pass
        
        if not target_id:
            bot.reply_to(message, "❌ Không tìm thấy người dùng!")
            return
        
        update_user(target_id, "coins", amount)
        bot.reply_to(message, f"✅ Đã set {format_number(amount)} coin cho {target}!")
        
    except ValueError:
        bot.reply_to(message, "⚠️ Vui lòng nhập số coin hợp lệ!")
    except Exception as e:
        bot.reply_to(message, f"❌ Lỗi: {str(e)}")

# /allow - Duyệt nhóm
@bot.message_handler(commands=['allow'])
def allow_command(message):
    if not is_admin(message.from_user.id):
        bot.reply_to(message, "❌ Chỉ Admin mới được duyệt nhóm!")
        return
    
    try:
        args = message.text.split()
        if len(args) != 2:
            bot.reply_to(message, "⚠️ Sai cú pháp!\n/allow <id>")
            return
        
        group_id = args[1]
        data = load_data()
        if group_id not in data["groups"]:
            data["groups"].append(group_id)
            save_data(data)
            bot.reply_to(message, f"✅ Đã duyệt nhóm {group_id}!")
        else:
            bot.reply_to(message, f"⚠️ Nhóm {group_id} đã được duyệt!")
        
    except Exception as e:
        bot.reply_to(message, f"❌ Lỗi: {str(e)}")

# /dele - Gỡ quyền nhóm
@bot.message_handler(commands=['dele'])
def dele_command(message):
    if not is_admin(message.from_user.id):
        bot.reply_to(message, "❌ Chỉ Admin mới được gỡ quyền nhóm!")
        return
    
    try:
        args = message.text.split()
        if len(args) != 2:
            bot.reply_to(message, "⚠️ Sai cú pháp!\n/dele <id>")
            return
        
        group_id = args[1]
        data = load_data()
        if group_id in data["groups"]:
            data["groups"].remove(group_id)
            save_data(data)
            bot.reply_to(message, f"✅ Đã gỡ quyền nhóm {group_id}!")
        else:
            bot.reply_to(message, f"⚠️ Nhóm {group_id} chưa được duyệt!")
        
    except Exception as e:
        bot.reply_to(message, f"❌ Lỗi: {str(e)}")

# /gift - Gift coin
@bot.message_handler(commands=['gift'])
def gift_command(message):
    if not is_admin(message.from_user.id):
        bot.reply_to(message, "❌ Chỉ Admin mới được gift coin!")
        return
    
    try:
        args = message.text.split()
        if len(args) != 3:
            bot.reply_to(message, "⚠️ Sai cú pháp!\n/gift <id> <số>")
            return
        
        target = args[1]
        amount = int(args[2])
        
        if amount <= 0:
            bot.reply_to(message, "⚠️ Số coin phải lớn hơn 0!")
            return
        
        target_id = None
        try:
            target_id = int(target)
        except:
            for user_id in load_data()["users"]:
                try:
                    user_info = bot.get_chat(int(user_id))
                    if user_info.username and user_info.username.lower() == target.lower():
                        target_id = int(user_id)
                        break
                except:
                    pass
        
        if not target_id:
            bot.reply_to(message, "❌ Không tìm thấy người dùng!")
            return
        
        user = get_user(target_id)
        user["coins"] += amount
        update_user(target_id, "coins", user["coins"])
        
        bot.reply_to(message, f"✅ Đã gift {format_number(amount)} coin cho {target}!")
        
    except ValueError:
        bot.reply_to(message, "⚠️ Vui lòng nhập số coin hợp lệ!")
    except Exception as e:
        bot.reply_to(message, f"❌ Lỗi: {str(e)}")

# /luck - Set tỉ lệ thắng
@bot.message_handler(commands=['luck'])
def luck_command(message):
    if not is_admin(message.from_user.id):
        bot.reply_to(message, "❌ Chỉ Admin mới được set tỉ lệ thắng!")
        return
    
    try:
        args = message.text.split()
        if len(args) != 3:
            bot.reply_to(message, "⚠️ Sai cú pháp!\n/luck <id> <%>")
            return
        
        target = args[1]
        percent = float(args[2])
        
        if percent < 0 or percent > 100:
            bot.reply_to(message, "⚠️ Tỉ lệ phải từ 0-100%!")
            return
        
        target_id = None
        try:
            target_id = int(target)
        except:
            for user_id in load_data()["users"]:
                try:
                    user_info = bot.get_chat(int(user_id))
                    if user_info.username and user_info.username.lower() == target.lower():
                        target_id = int(user_id)
                        break
                except:
                    pass
        
        if not target_id:
            bot.reply_to(message, "❌ Không tìm thấy người dùng!")
            return
        
        update_user(target_id, "luck", percent / 100)
        bot.reply_to(message, f"✅ Đã set tỉ lệ thắng {percent}% cho {target}!")
        
    except ValueError:
        bot.reply_to(message, "⚠️ Vui lòng nhập số hợp lệ!")
    except Exception as e:
        bot.reply_to(message, f"❌ Lỗi: {str(e)}")

# /unluck - Reset tỉ lệ thắng
@bot.message_handler(commands=['unluck'])
def unluck_command(message):
    if not is_admin(message.from_user.id):
        bot.reply_to(message, "❌ Chỉ Admin mới được reset tỉ lệ thắng!")
        return
    
    try:
        args = message.text.split()
        if len(args) != 2:
            bot.reply_to(message, "⚠️ Sai cú pháp!\n/unluck <id>")
            return
        
        target = args[1]
        
        target_id = None
        try:
            target_id = int(target)
        except:
            for user_id in load_data()["users"]:
                try:
                    user_info = bot.get_chat(int(user_id))
                    if user_info.username and user_info.username.lower() == target.lower():
                        target_id = int(user_id)
                        break
                except:
                    pass
        
        if not target_id:
            bot.reply_to(message, "❌ Không tìm thấy người dùng!")
            return
        
        update_user(target_id, "luck", 1.0)
        bot.reply_to(message, f"✅ Đã reset tỉ lệ thắng của {target} về bình thường!")
        
    except Exception as e:
        bot.reply_to(message, f"❌ Lỗi: {str(e)}")

# /nofi - Thông báo
@bot.message_handler(commands=['nofi'])
def nofi_command(message):
    if not is_admin(message.from_user.id):
        bot.reply_to(message, "❌ Chỉ Admin mới được gửi thông báo!")
        return
    
    try:
        args = message.text.split()
        if len(args) < 2:
            bot.reply_to(message, "⚠️ Sai cú pháp!\n/nofi <tin_nhắn> hoặc /nofi <id> <tin_nhắn>")
            return
        
        if len(args) >= 2 and args[1].isdigit():
            group_id = args[1]
            content = ' '.join(args[2:])
            if not content:
                bot.reply_to(message, "⚠️ Vui lòng nhập nội dung thông báo!")
                return
            bot.send_message(group_id, f"📢 THÔNG BÁO:\n{content}")
            bot.reply_to(message, f"✅ Đã gửi thông báo đến nhóm {group_id}!")
        else:
            content = ' '.join(args[1:])
            if not content:
                bot.reply_to(message, "⚠️ Vui lòng nhập nội dung thông báo!")
                return
            
            data = load_data()
            sent = 0
            for group_id in data["groups"]:
                try:
                    bot.send_message(group_id, f"📢 THÔNG BÁO:\n{content}")
                    sent += 1
                    time.sleep(0.5)
                except:
                    pass
            
            bot.reply_to(message, f"✅ Đã gửi thông báo đến {sent} nhóm!")
        
    except Exception as e:
        bot.reply_to(message, f"❌ Lỗi: {str(e)}")

# /goldhour - Kích hoạt giờ vàng
@bot.message_handler(commands=['goldhour'])
def goldhour_command(message):
    if not is_admin(message.from_user.id):
        bot.reply_to(message, "❌ Chỉ Admin mới được kích hoạt giờ vàng!")
        return
    
    data = load_data()
    duration = 600  # 10 phút
    
    data["gold_hour"]["active"] = True
    data["gold_hour"]["end_time"] = time.time() + duration
    data["gold_hour"]["multiplier"] = 2
    save_data(data)
    
    bot.reply_to(message, f"✨ GIỜ VÀNG ĐÃ ĐƯỢC KÍCH HOẠT!\n⏰ Thời gian: 10 phút\n💰 Tất cả game thưởng x2!")
    
    # Thông báo đến các nhóm
    for group_id in data["groups"]:
        try:
            bot.send_message(group_id, "✨ GIỜ VÀNG!\n💰 Tất cả game thưởng x2 trong 10 phút!")
            time.sleep(0.5)
        except:
            pass

# /addadmin - Thêm admin (Chỉ Owner)
@bot.message_handler(commands=['addadmin'])
def addadmin_command(message):
    if not is_owner(message.from_user.id):
        bot.reply_to(message, "❌ Chỉ Owner mới được thêm admin!")
        return
    
    try:
        args = message.text.split()
        if len(args) != 2:
            bot.reply_to(message, "⚠️ Sai cú pháp!\n/addadmin <id>")
            return
        
        admin_id = int(args[1])
        if admin_id not in ADMIN_IDS:
            ADMIN_IDS.append(admin_id)
            bot.reply_to(message, f"✅ Đã thêm {admin_id} vào danh sách admin!")
        else:
            bot.reply_to(message, f"⚠️ {admin_id} đã là admin!")
        
    except ValueError:
        bot.reply_to(message, "⚠️ Vui lòng nhập ID hợp lệ!")
    except Exception as e:
        bot.reply_to(message, f"❌ Lỗi: {str(e)}")

# /rmadmin - Xóa admin (Chỉ Owner)
@bot.message_handler(commands=['rmadmin'])
def rmadmin_command(message):
    if not is_owner(message.from_user.id):
        bot.reply_to(message, "❌ Chỉ Owner mới được xóa admin!")
        return
    
    try:
        args = message.text.split()
        if len(args) != 2:
            bot.reply_to(message, "⚠️ Sai cú pháp!\n/rmadmin <id>")
            return
        
        admin_id = int(args[1])
        if admin_id in ADMIN_IDS:
            ADMIN_IDS.remove(admin_id)
            bot.reply_to(message, f"✅ Đã xóa {admin_id} khỏi danh sách admin!")
        else:
            bot.reply_to(message, f"⚠️ {admin_id} không phải admin!")
        
    except ValueError:
        bot.reply_to(message, "⚠️ Vui lòng nhập ID hợp lệ!")
    except Exception as e:
        bot.reply_to(message, f"❌ Lỗi: {str(e)}")

# /maintenance - Bảo trì (Chỉ Owner)
@bot.message_handler(commands=['maintenance'])
def maintenance_command(message):
    if not is_owner(message.from_user.id):
        bot.reply_to(message, "❌ Chỉ Owner mới được bật/tắt bảo trì!")
        return
    
    try:
        args = message.text.split()
        if len(args) != 2:
            bot.reply_to(message, "⚠️ Sai cú pháp!\n/maintenance on/off")
            return
        
        status = args[1].lower()
        data = load_data()
        
        if status == "on":
            data["maintenance"] = True
            save_data(data)
            bot.reply_to(message, "🔧 Đã bật chế độ bảo trì! Chỉ Owner và Admin mới dùng được bot.")
        elif status == "off":
            data["maintenance"] = False
            save_data(data)
            bot.reply_to(message, "✅ Đã tắt chế độ bảo trì! Bot hoạt động bình thường.")
        else:
            bot.reply_to(message, "⚠️ Vui lòng chọn on hoặc off!")
        
    except Exception as e:
        bot.reply_to(message, f"❌ Lỗi: {str(e)}")

# /thanhtich - Xem thành tích
@bot.message_handler(commands=['thanhtich'])
def thanhtich_command(message):
    if not is_group_allowed(message.chat.id) and message.chat.type != "private":
        bot.reply_to(message, "❌ Nhóm chưa được duyệt để sử dụng bot!")
        return
    
    user = get_user(message.from_user.id)
    rank = get_rank(message.from_user.id)
    achievements = user.get("achievements", [])
    
    msg = f"{rank['icon']} [{rank['name']}] {message.from_user.first_name}\n"
    msg += "🏆 THÀNH TÍCH CỦA BẠN\n═" * 30 + "\n"
    
    if not achievements:
        msg += "❌ Chưa có thành tích nào!\n📝 Hãy chơi nhiều hơn để mở thành tích!"
    else:
        for ach in achievements:
            msg += f"✅ {ach}\n"
        msg += f"\n📊 Tổng: {len(achievements)} thành tích"
    
    bot.reply_to(message, msg)

# /thoigian - Xem thời gian còn lại Dân Chủ
@bot.message_handler(commands=['thoigian'])
def thoigian_command(message):
    if not is_group_allowed(message.chat.id) and message.chat.type != "private":
        bot.reply_to(message, "❌ Nhóm chưa được duyệt để sử dụng bot!")
        return
    
    user = get_user(message.from_user.id)
    if user.get("test_weapon_end", 0) > time.time():
        remaining = int(user["test_weapon_end"] - time.time())
        minutes = remaining // 60
        seconds = remaining % 60
        bot.reply_to(message, f"⏰ Còn {minutes}p {seconds}s để sử dụng 🗿 Dân Chủ!")
    else:
        bot.reply_to(message, "❌ Bạn không có Dân Chủ để thử!")

# ==================== CHẠY BOT ====================
print("🤖 Bot đang chạy...")
print(f"👑 Owner ID: {OWNER_IDS}")
print(f"👥 Admin: {ADMIN_IDS}")
print("=" * 40)

# Chạy bot
if __name__ == "__main__":
    # Backup tự động mỗi 24h
    def auto_backup():
        while True:
            time.sleep(86400)
            backup_data()
            print("✅ Đã backup data!")
    
    backup_thread = threading.Thread(target=auto_backup, daemon=True)
    backup_thread.start()
    
    bot.infinity_polling(timeout=10, long_polling_timeout=5)