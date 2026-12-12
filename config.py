
# =====================================
# FRUITY LLC BOT CONFIGURATION
# =====================================


# =====================================
# WELCOME CHANNEL
# =====================================

WELCOME_CHANNEL_ID = 1581284706568245319


# =====================================
# AUTOMATIC ROLES
# =====================================

HUMAN_ROLE_ID = 1541554587658625104

# Bots receive no automatic role.


# =====================================
# WELCOME MESSAGE CHANNELS
# =====================================

WELCOME_CHANNEL_LINKS = [

    1541550498925256744,

    1545439852487778455,

    1541550578495127592,

    1541551382958579782,

    1543030791599300759,

]


# =====================================
# EMOJIS
# =====================================

WAVE_EMOJI = "<a:Wave:1545873275635109972>"

HEART_EMOJI = "<a:Heart:1546417452915757076>"


# =====================================
# WELCOME MESSAGE
# =====================================

WELCOME_MESSAGE = (

    f"{WAVE_EMOJI} **Welcome to Fruity LLC!**\n\n"

    "We're so excited to have you join us, "
    "make sure to check out all the essential "
    "channels to get the full experience!\n\n"

    + "\n".join(
        f"<#{channel_id}>"
        for channel_id in WELCOME_CHANNEL_LINKS
    )

    + f"\n\nHope you enjoy your stay here {HEART_EMOJI}"

)
