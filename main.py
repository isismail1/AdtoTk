from pyrogram import Client, filters
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from pymongo import MongoClient

# তোর MongoDB লিংক
mongo_url = "mongodb+srv://earnuser1:EarnBot12345@cluster0.qxezs2j.mongodb.net/?appName=Cluster0"
cluster = MongoClient(mongo_url)
db = cluster["AdEarnGlobal"]
users = db["users"]

app = Client(
    "AdEarnGlobalBot",
    api_id=2040,
    api_hash="b18441a1ff607e10a989891a5462e627",
    bot_token="8263710617:AAGMeLR_9S8RKJMxUP8tf5aStUhrvBesbAU"
)

def get_user(uid):
    user = users.find_one({"_id": uid})
    if not user:
        user = {"_id": uid, "balance": 0, "ads": 0, "referrals": 0, "referred_by": None}
        users.insert_one(user)
    return user

@app.on_message(filters.command("start"))
async def start(client, message):
    uid = message.from_user.id
    args = message.text.split()
    user = get_user(uid)

    # রেফারেল চেক
    if len(args) > 1 and args[1].startswith("ref"):
        ref_code = args[1]
        try:
            ref_id = int(ref_code.replace("ref", ""))
            if ref_id != uid and users.find_one({"_id": ref_id}):
                # রেফারারকে ১০ সেন্ট
                users.update_one({"_id": ref_id}, {"$inc": {"balance": 10, "referrals": 1}})
                # নতুন ইউজারকে ১০ সেন্ট
                users.update_one({"_id": uid}, {"$inc": {"balance": 10}})
                users.update_one({"_id": uid}, {"$set": {"referred_by": ref_id}})
                await message.reply("🎉 রেফার বোনাস! আপনি + নতুন ইউজার দুজনেই +$0.10 পেয়েছেন!")
        except: pass

    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("📺 Watch Video & Earn $0.02", callback_data="watch")],
        [InlineKeyboardButton("👤 My Profile", callback_data="profile")],
        [InlineKeyboardButton("👥 Refer & Earn $0.10", url=f"https://t.me/AdEarnGlobal_Bot?start=ref{uid}")],
        [InlineKeyboardButton("💰 Withdraw ($2 Min)", callback_data="withdraw")]
    ])

    await message.reply(
        f"🌍 স্বাগতম {message.from_user.first_name}!\n\n"
        f"💰 বর্তমান ব্যালেন্স: ${user['balance']/100:.2f}\n"
        f"📺 প্রতি ভিডিও: $0.02 | 👥 প্রতি রেফার: $0.10\n"
        f"💸 উইথড্র মিনিমাম: $2.00 (২০ জন রেফার লাগবে)\n\n"
        "এখনই শুরু করুন 👇",
        reply_markup=keyboard
    )

@app.on_callback_query()
async def callback(client, query):
    uid = query.from_user.id
    user = get_user(uid)

    if query.data == "watch":
        await query.message.edit_text(
            "⏳ ভিডিও লোড হচ্ছে... ৩০ সেকেন্ড দেখুন → $0.02 পাবেন!\n\n"
            "<script src='//libtl.com/sdk.js' data-zone='10247526' data-sdk='show_10247526'></script>",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("✅ Claim $0.02", callback_data="claim")]
            ])
        )

    elif query.data == "claim":
        users.update_one({"_id": uid}, {"$inc": {"balance": 2, "ads": 1}})
        new_bal = get_user(uid)["balance"]
        await query.answer("+$0.02 যোগ হয়েছে! 🔥", show_alert=True)
        await query.message.edit_text(f"✅ সফল! নতুন ব্যালেন্স: ${new_bal/100:.2f}")

    elif query.data == "profile":
        await query.message.edit_text(
            f"👤 আপনার প্রোফাইল\n\n"
            f"নাম: {query.from_user.first_name}\n"
            f"💰 ব্যালেন্স: ${user['balance']/100:.2f}\n"
            f"📺 দেখা ভিডিও: {user['ads']} টি\n"
            f"👥 আপনার রেফার: {user['referrals']} জন\n"
            f"🔗 আপনার রেফার লিংক: t.me/AdEarnGlobal_Bot?start=ref{uid}"
        )

    elif query.data == "withdraw":
        if user["balance"] < 200:
            await query.answer("❌ মিনিমাম $2.00 লাগবে!", show_alert=True)
        elif user["referrals"] < 20:
            await query.answer(f"❌ উইথড্র করতে কমপক্ষে ২০ জন রেফার করতে হবে!\nআপনার আছে: {user['referrals']} জন", show_alert=True)
        else:
            await query.answer("✅ উইথড্র রিকোয়েস্ট গৃহীত! Admin আপনাকে ২৪ ঘণ্টার মধ্যে পেমেন্ট করবে।", show_alert=True)
            await query.message.edit_text(
                f"✅ উইথড্র রিকোয়েস্ট পাঠানো হয়েছে!\n"
                f"অ্যামাউন্ট: ${user['balance']/100:.2f}\n"
                f"আপনার রেফার: {user['referrals']} জন ✓\n\n"
                "Admin আপনার সাথে যোগাযোগ করবে।"
            )

print("Bot চালু হয়েছে...")
app.run()
