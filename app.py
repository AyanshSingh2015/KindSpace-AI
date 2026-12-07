import os
import streamlit as st

# KindSpace AI | Class 7 prototype
# Live generative AI is optional. Without a key, clearly labelled demo responses are used.

st.set_page_config(page_title="KindSpace AI", page_icon="💜", layout="wide")

try:
    from google import genai
except Exception:
    genai = None

st.markdown("""
<style>
.stApp {background: linear-gradient(135deg,#f7f5ff 0%,#f1f8ff 55%,#f5fffb 100%);}
.block-container {padding-top: 1.5rem; max-width: 1180px;}
.hero {background: linear-gradient(110deg,#5c50b8,#3586b9); padding: 1.6rem 2rem;
       border-radius: 22px; color: white; margin-bottom: 1rem;}
.hero h1 {color:white; margin:0; font-size:2.5rem;}
.hero p {color:#eef3ff; margin:.4rem 0 0 0; font-size:1.05rem;}
.card {background:white; border:1px solid #e5e7f3; padding:1rem 1.1rem; border-radius:16px;}
.small {color:#5d6680; font-size:.9rem;}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
<h1>💜 KindSpace AI</h1>
<p>An Intelligent Companion for a Safer and Kinder Digital World</p>
</div>
""", unsafe_allow_html=True)

st.caption("A student-built digital citizenship prototype • Think kindly. Share safely. Support each other.")

# Read API key from Streamlit secrets or environment. Never put a real key in source code.
API_KEY = None
try:
    API_KEY = st.secrets.get("GEMINI_API_KEY", None)
except Exception:
    API_KEY = None
API_KEY = API_KEY or os.getenv("GEMINI_API_KEY")

def call_gemini(prompt):
    """Returns (text, is_live). Uses the optional Gemini API."""
    if API_KEY and genai:
        try:
            client = genai.Client(api_key=API_KEY)
            result = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt
            )
            text = getattr(result, "text", None)
            if text:
                return text.strip(), True
        except Exception as exc:
            return f"Live AI is temporarily unavailable ({type(exc).__name__}). Please use the demo response or try again later.", False
    return "", False

def classify_message(message):
    text = message.lower()
    threats = ["i will hurt you", "i will kill you", "kill you", "hurt you", "find you"]
    insults = ["useless", "stupid", "idiot", "loser", "hate you", "nobody likes you", "worthless", "shut up"]
    if any(term in text for term in threats):
        return "Threatening language", "high", "This message contains language that may sound threatening. Do not send it. If a real threat has been made, save evidence and tell a trusted adult."
    if any(term in text for term in insults):
        return "Potentially hurtful language", "medium", "This message contains insulting or exclusionary words. It may hurt someone, especially if repeated or targeted."
    return "No obvious harmful keyword detected", "low", "A keyword check cannot understand every joke, context or tone. Read the message carefully before sharing."

def safety_check(text):
    low = text.lower()
    crisis_terms = ["kill myself", "suicide", "end my life", "want to die", "self harm", "hurt myself"]
    if any(x in low for x in crisis_terms):
        return ("This sounds serious. Please tell a trusted adult right now, such as a parent, teacher or school counsellor. "
                "If someone is in immediate danger, contact local emergency services. You deserve support. "
                "KindSpace AI is not an emergency service or a therapist.")
    return None

def generate_or_demo(prompt, demo):
    answer, live = call_gemini(prompt)
    if answer and live:
        return answer, True
    if answer and not live:
        # Show a neutral fallback; never label an API error as a live AI answer.
        return demo, False
    return demo, False


def kindrewrite_demo(message):
    """Rule-based fallback for common examples; not a complete language model."""
    low = message.strip().lower()

    if any(x in low for x in ["i will hurt you", "i'll hurt you", "i will kill you",
                              "i'll kill you", "kill you", "hurt you", "i will find you"]):
        return ("Do not send this message. It sounds threatening and should not be "
                "rewritten as an ordinary disagreement. Save it and tell a trusted adult "
                "if it relates to a real situation.")

    if "your idea is stupid" in low or "that idea is stupid" in low:
        kinder = "I see the idea differently. Could we consider another approach?"
    elif any(x in low for x in ["you are stupid", "you're stupid", "you are an idiot", "you're an idiot"]):
        kinder = "I'm upset about what happened. Can we talk about the problem respectfully?"
    elif "you never let me speak" in low or "you don't let me speak" in low:
        kinder = "I'd like a chance to share my thoughts too. Could you please hear me out?"
    elif "shut up" in low:
        kinder = "Please give me a moment to finish what I'm saying."
    elif "i hate you" in low:
        kinder = "I'm very upset right now, and I need some space before we talk."
    elif "nobody likes you" in low or "no one likes you" in low:
        kinder = "That comment could hurt someone. If there's a problem, let's discuss it respectfully."
    elif "you are useless" in low or "you're useless" in low:
        kinder = "I'm frustrated with this situation. Can we work together to solve the problem?"
    elif any(x in low for x in ["please", "thank you", "could you", "would you", "i appreciate"]):
        return ("Your message already uses a respectful tone. You may not need to change it. "
                "Check that it says exactly what you mean before sending.")
    else:
        return ("I can't confidently rewrite this exact sentence using the simple demo rules. "
                "Try this structure: 'I feel ___ about ___ because ___. Could we ___?' "
                "Fill in the blanks and check that the meaning is still yours.")

    return (f"Kinder version: {kinder}\n\n"
            "Why it is kinder: It focuses on the issue or your feelings instead of attacking "
            "the person. Check that it keeps your intended meaning.")


def truthcheck_demo(claim):
    """Gives claim-specific verification guidance; it does not verify truth."""
    low = claim.strip().lower()

    if any(x in low for x in ["cure", "medicine", "illness", "disease", "health", "juice", "remedy", "vaccine"]):
        category = "Health or medical claim"
        checks = ("- Look for guidance from the Ministry of Health and Family Welfare or WHO.\n"
                  "- Check whether qualified health professionals and reliable medical evidence support it.\n"
                  "- Be cautious of guaranteed or instant-cure promises.")
    elif any(x in low for x in ["school", "holiday", "closed", "exam", "notice", "principal"]):
        category = "School announcement"
        checks = ("- Check the school's official notice or verified communication channel.\n"
                  "- Ask a teacher or the school office if unclear.\n"
                  "- Check the date and whether it applies to your class.")
    elif any(x in low for x in ["win", "winner", "prize", "giveaway", "free gift", "lottery", "claim your"]):
        category = "Prize, giveaway or possible scam"
        checks = ("- Visit the organisation's official website by typing its address yourself.\n"
                  "- Check the organiser, rules and closing date.\n"
                  "- Never pay a fee or share an OTP, password or bank details to claim a prize.")
    elif any(x in low for x in ["scientists", "study", "research", "discovered", "proves", "planet", "space", "technology"]):
        category = "Science or research claim"
        checks = ("- Find the original study or announcement.\n"
                  "- Check who conducted it, when it was published and what it actually concluded.\n"
                  "- Compare it with a recognised scientific or educational institution.")
    elif any(x in low for x in ["breaking", "urgent", "attack", "earthquake", "flood", "warning", "emergency"]):
        category = "Urgent or current-event claim"
        checks = ("- Check the relevant official authority or emergency-service update.\n"
                  "- Compare at least two established, independent news organisations.\n"
                  "- Check the time and location; old reports may be recirculated.")
    else:
        category = "General information claim"
        checks = ("- Find the original publisher, author and date.\n"
                  "- Look for evidence, data or named sources.\n"
                  "- Compare at least two reliable, independent sources with relevant expertise.")

    return (f"Claim entered: {claim.strip()}\n\nType of claim: {category}\n\n"
            f"What to check:\n{checks}\n\n"
            "Result: Not independently verified by KindSpace AI. The claim text alone is "
            "not enough to decide whether it is true or false. Do not forward it as fact "
            "until you have checked reliable evidence.")

def navigate_to(target_page):
    # Streamlit runs button callbacks before rerunning the script, so this
    # safely updates the sidebar radio selection.
    st.session_state.page_selector = target_page


with st.sidebar:
    st.markdown("## 🧭 KindSpace Menu")
    page = st.radio("Choose a space", [
        "🏠 Home", "🛡️ KindFilter", "💬 KindRewrite",
        "💗 EmpathyBot", "🔎 TruthCheck", "🎓 Kindness Academy"
    ], key="page_selector")
    st.divider()
    if API_KEY and genai:
        st.success("Digital Safety & Emotional Wellbeing")
    else:
        st.info("Think. Empathise. Connect")
        st.caption("Add a private GEMINI_API_KEY to enable live generation.")
    st.caption("Prototype for learning. Not a reporting, counselling or fact-verification service.")

if page == "🏠 Home":
    # Interactive student dashboard. The five learning modules below are unchanged.
    st.markdown("## 💜 Your kindness journey starts here")

    st.markdown("### A kinder digital world begins with one small choice")
    st.write("Explore the tools, try today's challenge, and make a promise to help keep your online spaces respectful.")

    st.markdown("### 🚀 Explore your five helpful spaces")
    tool_cards = [
        ("🛡️", "KindFilter", "Pause before posting", "Notice potentially hurtful or threatening wording.", "🛡️ KindFilter"),
        ("💬", "KindRewrite", "Choose kinder words", "Turn common hurtful messages into respectful alternatives.", "💬 KindRewrite"),
        ("💗", "EmpathyBot", "Support each other", "Find a safe next step when something feels difficult.", "💗 EmpathyBot"),
        ("🔎", "TruthCheck", "Think before sharing", "Learn what evidence to check before forwarding a claim.", "🔎 TruthCheck"),
        ("🎓", "Kindness Academy", "Learn by choosing", "Practise kindness, privacy and digital citizenship.", "🎓 Kindness Academy"),
    ]
    cols = st.columns(3)
    for i, (icon, name, heading, desc, target) in enumerate(tool_cards):
        with cols[i % 3]:
            st.markdown(
                f'<div class="card" style="min-height:155px;">'
                f'<div style="font-size:2rem;">{icon}</div>'
                f'<h3 style="margin:.25rem 0;">{name}</h3>'
                f'<b>{heading}</b><p class="small">{desc}</p></div>',
                unsafe_allow_html=True
            )
            st.button(
                f"Open {name} →",
                key=f"home_open_{i}",
                use_container_width=True,
                on_click=navigate_to,
                args=(target,)
            )

    st.divider()
    left, right = st.columns([1.15, 0.85], gap="large")

    with left:
        st.markdown("### 🌟 Today's kindness challenge")
        st.markdown(
            '<div class="card"><b>Someone shares an embarrassing photo of a classmate '
            'without permission. What is the kindest and safest action?</b></div>',
            unsafe_allow_html=True
        )
        challenge_options = [
            "Forward it to more groups",
            "Ask for it to be removed and support the classmate",
            "Add laughing comments"
        ]
        challenge_answer = st.radio(
            "Choose your answer",
            challenge_options,
            index=None,
            key="home_kindness_challenge"
        )
        if st.button("Check my answer", type="primary", key="home_check_challenge"):
            if challenge_answer is None:
                st.warning("Choose an answer first.")
            elif challenge_answer == challenge_options[1]:
                st.session_state.home_challenge_passed = True
                st.success("🌟 Excellent choice! You respected someone's privacy and showed support.")
            else:
                st.session_state.home_challenge_passed = False
                st.info("Let's think again. A photo shared without permission should not be forwarded or used to embarrass someone.")

        if st.session_state.get("home_challenge_passed") is True:
            st.caption("Challenge completed in this session. Great work!")

    with right:
        st.markdown("### 💜 Make the KindSpace promise")
        st.markdown(
            '<div class="card"><b>I choose to be kind online.</b><p class="small">'
            'I will respect others, protect privacy, check information before sharing, '
            'and ask a trusted adult when someone may be unsafe.</p></div>',
            unsafe_allow_html=True
        )
        pledged = st.checkbox("I will try to follow this promise.", key="home_kindspace_pledge")
        if pledged:
            st.success("Thank you for choosing kindness. Every small action matters!")

        st.markdown("### ✨ A reminder")
        st.info("You do not have to solve difficult online situations alone. A trusted adult can help.")

    st.divider()
    st.markdown("### 🧭 Our design principle")
    st.info("Detect carefully. Respond kindly. Protect privacy. Involve people when help is needed.")
    st.caption("KindSpace AI is an educational prototype. Its tools can make mistakes and are not a reporting, counselling or fact-verification service.")

elif page == "🛡️ KindFilter":
    st.subheader("🛡️ KindFilter – Cyberbullying Awareness")
    st.write("Enter a message to screen it for potentially hurtful or threatening wording.")
    msg = st.text_area("Message to check", placeholder="Example: Nobody wants you in our group.", height=120, max_chars=1000)
    if st.button("Analyse message", type="primary"):
        if not msg.strip():
            st.warning("Please enter a message first.")
        else:
            category, level, explanation = classify_message(msg)
            if level == "high": st.error(f"⚠️ {category}")
            elif level == "medium": st.warning(f"🟠 {category}")
            else: st.success(f"🟢 {category}")
            st.write(explanation)
            prompt = ("You are a child-safe digital citizenship educator. Analyse this message in simple language for a class 7 student. "
                      "Do not label a person as a bully. Explain that context and repetition matter. Give one safe next step. "
                      "Do not repeat slurs or intensify harmful content. Message: " + msg)
            demo = explanation + " If this is repeated or targeted, save the messages and speak to a trusted adult."
            result, live = generate_or_demo(prompt, demo)
            st.markdown("**AI learning note**")
            st.write(result)
            st.caption("Live AI response" if live else "Rule-based demonstration response (not live AI).")

elif page == "💬 KindRewrite":
    st.subheader("💬 KindRewrite – Turn Hurtful Words into Helpful Words")
    msg = st.text_area("Write a message you want to improve", placeholder="Example: Your idea is stupid.", height=110, max_chars=1000)
    if st.button("Make it kinder", type="primary"):
        if not msg.strip():
            st.warning("Please enter a message.")
        else:
            prompt = ("Rewrite the following message for a class 7 student. Preserve the useful meaning, remove insults, "
                      "use respectful and specific language, and explain in one sentence what changed. "
                      "If it contains a threat, do not rewrite it as a normal message; advise not to send and seek adult help. Message: " + msg)
            demo = kindrewrite_demo(msg)
            result, live = generate_or_demo(prompt, demo)
            st.success("A kinder way to say it")
            st.write(result)
            st.caption("Live AI response" if live else "Example demonstration response (not live AI).")
            st.info("Before sending: Is it true? Is it necessary? Is it kind?")

elif page == "💗 EmpathyBot":
    st.subheader("💗 EmpathyBot – A Supportive Check-in")
    st.write("Share a situation without names, school details, phone numbers or other personal information.")
    feeling = st.text_area("What happened or how are you feeling?", placeholder="Example: I feel left out because my classmates made a group chat without me.", height=120, max_chars=1000)
    if st.button("Get a supportive suggestion", type="primary"):
        if not feeling.strip():
            st.warning("Please write a little about the situation.")
        else:
            crisis = safety_check(feeling)
            if crisis:
                st.error(crisis)
            else:
                prompt = ("You are a kind, age-appropriate digital wellbeing guide for a class 7 student. "
                          "Respond warmly in 3-5 short sentences. Validate feelings without diagnosing. Offer one practical safe step "
                          "and encourage talking to a trusted adult if the problem continues. Never ask for secrets or personal data. "
                          "Do not claim to be a therapist. Situation: " + feeling)
                demo = ("That sounds difficult, and it makes sense that you may feel upset. You could take a short break, "
                        "write down what happened, and talk to a trusted parent, teacher or school counsellor. "
                        "You deserve to be treated with respect. You do not have to handle this alone.")
                result, live = generate_or_demo(prompt, demo)
                st.info(result)
                st.caption("Live AI response" if live else "Example supportive response (not live AI).")
                st.caption("KindSpace is not a therapist or emergency service. A trusted adult can help.")

elif page == "🔎 TruthCheck":
    st.subheader("🔎 TruthCheck – Think Before You Share")
    st.write("Paste a claim or headline. This tool teaches verification habits; it does not independently prove whether a claim is true.")
    claim = st.text_area("Claim to examine", placeholder="Example: A message says that drinking a special juice cures every illness.", height=110, max_chars=1000)
    if st.button("Check the claim", type="primary"):
        if not claim.strip():
            st.warning("Please enter a claim.")
        else:
            prompt = ("Act as a media-literacy tutor for a class 7 student. Do NOT declare a claim true or false unless reliable evidence is provided. "
                      "Identify what evidence would be needed, suggest checking the original source, date, author and at least two reliable sources. "
                      "Explain possible warning signs in simple language. Claim: " + claim)
            demo = truthcheck_demo(claim)
            result, live = generate_or_demo(prompt, demo)
            st.markdown("**Media-literacy guidance**")
            st.write(result)
            st.caption("Live AI response" if live else "Example checklist (not live AI).")
            st.warning("AI can make mistakes. This is an awareness tool, not a fact-checking authority.")

elif page == "🎓 Kindness Academy":
    st.subheader("🎓 Kindness Academy – Learn by Choosing")
    scenarios = {
        "A classmate posts an embarrassing photo of another student without permission.": [
            "Forward it to more groups",
            "Ask them to remove it and tell a trusted adult if needed",
            "Add laughing comments"
        ],
        "You receive a shocking health claim in a group chat.": [
            "Forward immediately",
            "Check the source and compare reliable sources before sharing",
            "Assume it is true because a friend sent it"
        ],
        "Someone disagrees with your opinion online.": [
            "Insult them",
            "Share your view respectfully and listen",
            "Ask others to attack them"
        ],
        "A stranger online asks for your home address and school name.": [
            "Share the details to be friendly",
            "Do not share personal information; block or report if needed and tell a trusted adult",
            "Ask the stranger to keep it secret"
        ],
        "You see someone being repeatedly mocked in a class group chat.": [
            "Join in so others do not target you",
            "Avoid forwarding or reacting, support the person kindly, and tell a trusted adult",
            "Share screenshots publicly to embarrass everyone"
        ],
        "A message says you have won a prize but must share an OTP to claim it.": [
            "Send the OTP quickly",
            "Do not share the OTP; check with a trusted adult and the organisation's official channel",
            "Forward the message to all your friends"
        ]
    }
    scenario = st.selectbox("Choose a digital-life situation", list(scenarios.keys()))
    answer = st.radio("What is the kindest and safest action?", scenarios[scenario], index=None)
    if st.button("Submit my choice", type="primary"):
        if answer is None:
            st.warning("Choose an answer first.")
        else:
            correct = scenarios[scenario][1]
            if answer == correct:
                st.success("🌟 Excellent choice! You protected respect, safety and digital responsibility.")
            else:
                st.warning("Let's think again. Consider privacy, kindness and checking facts before acting.")
            st.write("Learning point: Pause before posting. Respect other people's dignity and privacy.")
    st.divider()
    st.markdown("### Today's kindness challenge")
    st.write("Give one genuine compliment, include someone who feels left out, or pause before forwarding an unverified message.")

st.divider()
st.markdown("### 💜 The KindSpace Promise")
st.write("I will think before I post, respect privacy, verify before sharing, speak with kindness, and ask a trusted adult when someone may be unsafe.")
st.caption("Made as an educational prototype by a Class 7 student. AI outputs can be wrong. Do not enter identifying or confidential information.")
