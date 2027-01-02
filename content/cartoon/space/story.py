"""What happens without a spacesuit in space. vo and cap have the same word count on each line.
Facts: 10 to 15 seconds until you faint, never hold your breath, the body swells but the skin holds, saliva and tears boil, no instant freezing because a vacuum
does not carry heat away (Live Science and Space.com with ESA's experts); about 90 seconds to a couple of minutes to be brought back, a technician in a vacuum
chamber in 1965 recovered (Scientific American). Sound needs air or another material to travel (Smithsonian, How Things Fly)."""
VOICE, RATE = "hi-IN-MadhurNeural", "+14%"
LINES = [
    ("a", "अगर आप बिना स्पेससूट के, अंतरिक्ष में चले जाएँ, तो क्या होगा?", "Agar aap bina SPACESUIT ke, ANTARIKSH mein chale jayein, to kya hoga?"),
    ("b", "क्या शरीर फट जाएगा? नहीं! ऐसा सिर्फ़ फ़िल्मों में होता है!", "Kya shareer PHAT jayega? NAHI! Aisa sirf FILMON mein hota hai!"),
    ("c", "क्या आप तुरंत बर्फ़ बन जाओगे? वो भी नहीं!", "Kya aap turant BARF ban jaoge? Wo bhi NAHI!"),
    ("d", "क्योंकि वहाँ हवा ही नहीं है, जो शरीर की गर्मी जल्दी ले जाए!", "Kyunki wahan HAWA hi nahi hai, jo shareer ki GARMI jaldi le jaye!"),
    ("e", "पर आपके पास, सिर्फ़ दस से पंद्रह सेकंड हैं! फिर आप बेहोश!", "Par aapke paas, sirf 10 se 15 SECOND hain! Phir aap BEHOSH!"),
    ("f", "और साँस मत रोकना! अंदर की हवा फैलेगी, और फेफड़े फट सकते हैं!", "Aur SAANS mat rokna! Andar ki hawa PHAILEGI, aur PHEPHDE phat sakte hain!"),
    ("g", "फिर शरीर, गुब्बारे जैसा फूलने लगेगा!", "Phir shareer, GUBBARE jaisa PHOOLNE lagega!"),
    ("h", "मुँह की थूक और आँसू, उबलने लगेंगे!", "Munh ki THOOK aur AANSU, UBALNE lagenge!"),
    ("i", "चिल्लाओगे, तो कोई सुनेगा भी नहीं! आवाज़ को हवा चाहिए!", "CHILLAOGE, to koi sunega bhi NAHI! Awaaz ko HAWA chahiye!"),
    ("j", "पर अगर डेढ़ मिनट के अंदर, कोई वापस ले आए, तो जान बच सकती है!", "Par agar DEDH MINUTE ke andar, koi WAPAS le aaye, to JAAN bach sakti hai!"),
    ("k", "इसीलिए स्पेससूट, हवा भी देता है, और दबाव भी!", "Isiliye SPACESUIT, HAWA bhi deta hai, aur DABAAV bhi!"),
    ("l", "ये वीडियो दोस्तों को भेजो, और ये बटन दबाओ!", "Ye video DOSTON ko bhejo, aur ye button dabao!"),
]
for _i, _v, _c in LINES:
    assert len(_v.split()) == len(_c.split()), _i
