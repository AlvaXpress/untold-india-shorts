"""What happens when you get stuck in quicksand. vo and cap have the same word count on each line.
Facts: quicksand is about twice as dense as the body, so people float at about waist depth; pulling one leg out takes about the force that lifts a small car;
lie back, then move the legs slowly so that water gets in (Live Science on Khaldoun et al., Nature 2005; BBC Science Focus). The tide is the real danger
(BBC Science Focus, Countryfile). Spread your weight, call for help, others must stay away (HM Coastguard)."""
VOICE, RATE = "hi-IN-MadhurNeural", "+14%"
LINES = [
    ("a", "अगर आप दलदल में फँस जाएँ, तो क्या होगा?", "Agar aap DALDAL mein phas jayein, to kya hoga?"),
    ("b", "फ़िल्मों में तो, पूरा इंसान अंदर डूब जाता है!", "FILMON mein to, poora insaan andar DOOB jaata hai!"),
    ("c", "पर असल में, आप सिर्फ़ कमर तक धँसते हो!", "Par ASAL mein, aap sirf KAMAR tak dhanste ho!"),
    ("d", "क्योंकि दलदल की रेत, शरीर से दोगुनी भारी होती है! इसलिए आप उसमें तैरते हो!", "Kyunki daldal ki RET, shareer se DOGUNI bhaari hoti hai! Isliye aap usmein TAIRTE ho!"),
    ("e", "पर ज़ोर से पैर खींचोगे, तो रेत और जकड़ लेगी!", "Par ZOR se pair kheenchoge, to ret aur JAKAD legi!"),
    ("f", "एक पैर निकालने में, छोटी कार उठाने जितना ज़ोर लगता है!", "EK PAIR nikaalne mein, chhoti CAR uthane jitna zor lagta hai!"),
    ("g", "और असली खतरा है, समुद्र का पानी चढ़ना!", "Aur ASLI KHATRA hai, samundar ka PAANI chadhna!"),
    ("h", "तो क्या करें? घबराओ मत, और बैग फेंक दो!", "To kya karein? GHABRAO MAT, aur BAG phenk do!"),
    ("i", "अब पीछे लेट जाओ, ताकि वज़न फैल जाए!", "Ab peeche LET JAO, taaki VAZAN phail jaye!"),
    ("j", "फिर पैर धीरे धीरे हिलाओ, पानी अंदर जाएगा, और रेत ढीली हो जाएगी!", "Phir PAIR dheere dheere hilao, PAANI andar jayega, aur ret DHEELI ho jayegi!"),
    ("k", "कोई और फँसा हो, तो पास मत जाओ! तुरंत एक एक दो पर कॉल करो!", "Koi aur phasa ho, to PAAS MAT JAO! Turant 1 1 2 par CALL karo!"),
    ("l", "ये वीडियो दोस्तों को भेजो, और ये बटन दबाओ!", "Ye video DOSTON ko bhejo, aur ye button dabao!"),
]
for _i, _v, _c in LINES:
    assert len(_v.split()) == len(_c.split()), _i
