import math
import secrets
import string
import streamlit as st

st.set_page_config(
    page_title="PassGenius",
    page_icon="🛡️",
    layout="wide"
)

# Theme settings
dark = st.sidebar.toggle("🌙 Dark Mode", value=False)

if dark:
    bg = "#111827"
    card = "#1f2937"
    fg = "#f9fafb"
    gradient = "#312e81"
else:
    bg = "#f5f3ff"
    card = "#ffffff"
    fg = "#24183d"
    gradient = "#ddd6fe"

# Custom dashboard design
st.markdown(f"""
<style>
.stApp {{
    background: linear-gradient(
        135deg, {bg}, {gradient}, {bg}
    ) !important;
    color: {fg};
}}

[data-testid="stVerticalBlockBorderWrapper"] {{
    background: {card};
    border: 1px solid #a78bfa !important;
    border-radius: 24px !important;
    padding: 18px !important;
    box-shadow: 0 8px 25px #7c3aed25;
}}

.hero {{
    text-align: center;
    padding: 25px 10px;
}}

.hero h1 {{
    font-size: 54px;
    color: #8b5cf6 !important;
    font-weight: 800;
    margin: 10px 0;
}}

.hero p {{
    color: {fg};
    font-size: 18px;
}}

.tag {{
    display: inline-block;
    background: #7c3aed;
    color: white;
    padding: 7px 18px;
    border-radius: 30px;
    font-size: 12px;
}}

.stButton > button {{
    background: linear-gradient(
        90deg, #6d28d9, #9333ea
    ) !important;
    color: white !important;
    border: none !important;
    border-radius: 14px !important;
    min-height: 46px;
    font-weight: bold;
    width: 100%;
}}

.stButton > button:hover {{
    box-shadow: 0 4px 16px #9333ea80;
}}

[data-testid="stSidebar"] {{
    background: {card};
}}

h2, h3 {{
    color: #8b5cf6 !important;
}}

[data-testid="stCodeBlock"] {{
    border-radius: 12px;
    border: 1px solid #a78bfa;
}}

</style>
""", unsafe_allow_html=True)

# Header
st.markdown("""
<div class="hero">
    <span class="tag">🛡️ SECURITY TOOL</span>
    <h1>PassGenius</h1>
    <p>Smart & Secure Password Generator</p>
    <small>LOCAL • RANDOM • NO DATABASE</small>
</div>
""", unsafe_allow_html=True)

# Session storage
if "passwords" not in st.session_state:
    st.session_state.passwords = []
    st.session_state.bits = 0

# Secure password generation
def generate_password(length, groups):
    pool = "".join(groups)

    password = [
        secrets.choice(group)
        for group in groups
    ]

    while len(password) < length:
        password.append(secrets.choice(pool))

    secrets.SystemRandom().shuffle(password)

    return "".join(password)


# Estimated crack time
def crack_time(bits):
    seconds = (2 ** bits) / 100_000_000_000 / 2

    if seconds < 1:
        return "Less than 1 second"

    if seconds < 60:
        return f"{seconds:.1f} seconds"

    if seconds < 3600:
        return f"{seconds / 60:.1f} minutes"

    if seconds < 86400:
        return f"{seconds / 3600:.1f} hours"

    if seconds < 31536000:
        return f"{seconds / 86400:.1f} days"

    years = seconds / 31536000

    if years >= 1e12:
        return f"{years / 1e12:.1f} trillion years"

    if years >= 1e9:
        return f"{years / 1e9:.1f} billion years"

    if years >= 1e6:
        return f"{years / 1e6:.1f} million years"

    return f"{years:,.0f} years"


# Two dashboard panels
left, right = st.columns(2, gap="large")

with left:
    with st.container(border=True, key="options_card"):

        st.subheader("⚙️ Password Options")

        length = st.slider(
            "📏 Password Length",
            8, 64, 20
        )

        upper = st.toggle("🔠 Uppercase (A-Z)", True)
        lower = st.toggle("🔡 Lowercase (a-z)", True)
        numbers = st.toggle("🔢 Numbers (0-9)", True)
        symbols = st.toggle("✨ Special Symbols", True)

        exclude = st.toggle(
            "🚫 Exclude Similar Characters",
            False
        )

        count = st.slider(
            "🎲 Number of Passwords",
            1, 10, 5
        )

        groups = []

        if upper:
            groups.append(string.ascii_uppercase)

        if lower:
            groups.append(string.ascii_lowercase)

        if numbers:
            groups.append(string.digits)

        if symbols:
            groups.append("!@#$%^&*()_+-=")

        if exclude:
            groups = [
                "".join(
                    c for c in group
                    if c not in "Il1O0o"
                )
                for group in groups
            ]

        if st.button("🔐 Generate Passwords"):

            if not groups:
                st.warning(
                    "Select at least one character type."
                )

            else:
                st.session_state.passwords = [
                    generate_password(length, groups)
                    for _ in range(count)
                ]

                pool_size = sum(
                    len(group) for group in groups
                )

                st.session_state.bits = (
                    length * math.log2(pool_size)
                )

                st.success("Passwords generated!")


with right:
    with st.container(border=True):

        st.subheader("🔑 Results Vault")

        show = st.toggle(
            "👁️ Show Passwords",
            value=False
        )

        passwords = st.session_state.passwords

        if passwords:

            for i, password in enumerate(passwords, 1):

                st.caption(f"Password {i}")

                if show:
                    st.code(password, language=None)
                else:
                    st.code(
                        "•" * len(password),
                        language=None
                    )

            bits = st.session_state.bits

            if bits >= 80:
                strength = "Very Strong"
            elif bits >= 60:
                strength = "Strong"
            elif bits >= 40:
                strength = "Medium"
            else:
                strength = "Weak"

            st.divider()

            st.subheader("🛡️ Password Strength")

            st.progress(min(bits / 100, 1.0))

            st.success(f"Strength: {strength}")

            st.caption(
                f"Approximate search space: {bits:.0f} bits"
            )

            st.subheader("⏳ Crack Time Estimate")

            st.info(crack_time(bits))

            st.caption(
                "Illustrative estimate at 100 billion "
                "guesses per second, assuming random "
                "characters. Actual security varies."
            )

            st.caption(
                "Enable Show Passwords to copy "
                "a generated password using the copy icon."
            )

            if st.button("🗑️ Clear Results"):

                st.session_state.passwords = []
                st.session_state.bits = 0

                st.rerun()

        else:
            st.info(
                "Generate passwords to see results."
            )

# Footer
st.divider()

st.markdown(
    "<center>🛡️ PassGenius | Secure Password Generator</center>",
    unsafe_allow_html=True
)


st.markdown("""
<style>
.st-key-options_card,
.st-key-results_card {
    background: #ffffff !important;
    border: 2px solid #c4b5fd !important;
    border-radius: 25px !important;
    padding: 25px !important;
    box-shadow: 0 10px 30px
        rgba(109, 40, 217, 0.20) !important;
}

.st-key-options_card h3,
.st-key-results_card h3 {
    color: #6d28d9 !important;
    font-weight: 800 !important;
}

.stButton > button {
    width: 100%;
    min-height: 48px;
    border-radius: 15px !important;
    background: linear-gradient(
        90deg, #6d28d9, #a855f7
    ) !important;
    color: white !important;
    font-weight: bold !important;
}
</style>
""", unsafe_allow_html=True)