"""Somebody gets an electric shock. vo and cap have the same word count on each line.
Facts: never touch a person still in contact, switch off the source, else use dry cardboard, plastic or wood, stay at least 6 m (20 ft) from a high-voltage
wire, CPR if there is no breathing or movement (Mayo Clinic); stand on dry insulating material, broom handle or wooden pole (St John Ambulance); wooden broom
handle, wet places, see a doctor even after a mild shock (Better Health Channel, Victoria); above about 10 mA muscles freeze and a hand can't let go (eLCOSH)."""
VOICE, RATE = "hi-IN-MadhurNeural", "+14%"
LINES = [
    ("a", "अगर आपके सामने, किसी को करंट लग जाए,", "Agar aapke saamne, kisi ko CURRENT lag jaye,"),
    ("b", "तो सबसे बड़ी ग़लती क्या है?", "To sabse badi GALTI kya hai?"),
    ("c", "उसको छूना! छुआ, तो करंट आपको भी लगेगा!", "Usko CHHOONA! Chhua, to current AAPKO bhi lagega!"),
    ("d", "वो खुद छोड़ क्यों नहीं पाता? क्योंकि करंट से हाथ की मांसपेशियाँ जकड़ जाती हैं!", "Wo khud chhod kyun nahi paata? Kyunki current se HAATH ki maanspeshiyan JAKAD jaati hain!"),
    ("e", "सबसे पहले, मेन स्विच बंद करो, या प्लग निकालो!", "Sabse pehle, MAIN SWITCH band karo, ya PLUG nikaalo!"),
    ("f", "स्विच दूर है? तो सूखी लकड़ी या प्लास्टिक से, तार को हटाओ!", "Switch door hai? To SOOKHI LAKDI ya PLASTIC se, taar ko HATAO!"),
    ("g", "गीले हाथ, गीला फ़र्श, और लोहे की चीज़? बिल्कुल नहीं!", "GEELE haath, geela FARSH, aur LOHE ki cheez? Bilkul NAHI!"),
    ("h", "बिजली का बड़ा तार गिरा हो, तो कम से कम छह मीटर दूर रहो!", "Bijli ka bada TAAR gira ho, to kam se kam 6 METRE door raho!"),
    ("i", "अब एक एक दो पर कॉल करो, साँस ना चले, तो सीपीआर शुरू करो!", "Ab 1 1 2 par call karo, SAANS na chale, to CPR shuru karo!"),
    ("j", "झटका हल्का था? तब भी डॉक्टर को ज़रूर दिखाओ!", "Jhatka halka tha? Tab bhi DOCTOR ko zaroor dikhao!"),
    ("k", "याद रखो: छूना नहीं, स्विच बंद, सूखी लकड़ी!", "Yaad rakho: CHHOONA NAHI, SWITCH BAND, SOOKHI LAKDI!"),
    ("l", "ये वीडियो घरवालों को भेजो, और ये बटन दबाओ!", "Ye video GHARWALON ko bhejo, aur ye button dabao!"),
]
for _i, _v, _c in LINES:
    assert len(_v.split()) == len(_c.split()), _i
