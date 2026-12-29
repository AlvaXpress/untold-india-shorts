"""Angithi (coal brazier) in a closed room. vo and cap have the same word count on each line.
Facts: CO binds haemoglobin 210 times as strongly as oxygen, firepots in closed rooms, victims often asleep, mostly winter, headache, dizziness, weakness, nausea
(AIIMS New Delhi autopsy study, PMC5848400); no colour, no smell, go outside, get help (NHS); charcoal gives CO until fully out, never indoors even with
ventilation (US CPSC 1999); over a third of CO deaths happen in sleep (Harvard Health); two such cases in Punjab and Bihar (News Arena India, Jan 2026)."""
VOICE, RATE = "hi-IN-MadhurNeural", "+14%"
LINES = [
    ("a", "ठंड में, बंद कमरे में अंगीठी जलाकर सो जाओ,", "Thand mein, band kamre mein ANGITHI jalakar so jao,"),
    ("b", "तो रात में क्या होगा?", "to raat mein kya hoga?"),
    ("c", "जलता कोयला चुपचाप, कार्बन मोनोऑक्साइड गैस छोड़ता है!", "Jalta koyla chupchaap, CARBON MONOXIDE gas chhodta hai!"),
    ("d", "ना रंग, ना बदबू, आपको पता ही नहीं चलेगा!", "Na RANG, na BADBOO, aapko pata hi nahi chalega!"),
    ("e", "ये गैस खून में ऑक्सीजन की सीट छीन लेती है, दो सौ गुना ज़्यादा पकड़ से!", "Ye gas khoon mein OXYGEN ki seat chheen leti hai, 2 sau guna zyada pakad se!"),
    ("f", "पहले सिर दर्द, फिर चक्कर, उल्टी, और कमज़ोरी!", "Pehle SIR DARD, phir CHAKKAR, ULTI, aur kamzori!"),
    ("g", "और अगर नींद में हो, तो शायद आँख ही ना खुले!", "Aur agar NEEND mein ho, to shayad aankh hi na khule!"),
    ("h", "धुआँ नहीं दिख रहा? लाल कोयला तब भी गैस छोड़ता है!", "DHUAAN nahi dikh raha? Laal koyla tab bhi gas chhodta hai!"),
    ("i", "खिड़की थोड़ी खोलना भी काफ़ी नहीं! अंगीठी कमरे में रखो ही मत!", "KHIDKI thodi kholna bhi kaafi nahi! Angithi kamre mein rakho hi MAT!"),
    ("j", "सिर घूमे, तो सबको लेकर तुरंत बाहर भागो, और एक एक दो पर कॉल करो!", "Sir ghoome, to sabko lekar turant BAHAR bhaago, aur 1 1 2 par call karo!"),
    ("k", "याद रखो: अंगीठी बाहर, रजाई अंदर!", "Yaad rakho: ANGITHI BAHAR, RAJAI ANDAR!"),
    ("l", "ये वीडियो घरवालों को भेजो, और ये बटन दबाओ!", "Ye video GHARWALON ko bhejo, aur ye button dabao!"),
]
for _i, _v, _c in LINES:
    assert len(_v.split()) == len(_c.split()), _i
