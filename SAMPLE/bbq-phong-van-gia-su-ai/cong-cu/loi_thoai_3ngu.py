"""Bảng lời thoại 3 ngôn ngữ (ES gốc lấy từ biến thể, EN và HI dịch ở đây) -> LOI-THOAI-3-NGON-NGU.md.
  .venv\\Scripts\\python.exe SAMPLE\\bbq-phong-van-gia-su-ai\\cong-cu\\loi_thoai_3ngu.py
Quy tắc người dùng chốt 01/12/2026: đoạn nào kịch bản gốc là tiếng Anh thì bản dịch GIỮ NGUYÊN tiếng Anh.
Ngoại lệ đã chốt: bản Hindi đổi quê "Mexico" thành "India" (lượt 34, 35). Mốc hẹn phỏng vấn thống nhất 3 tuần."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
GOC = os.path.normpath(os.path.join(HERE, ".."))

# lượt: (English, Hindi)
DICH = {
    2: ("Twenty-three. She dropped out of school to have a baby.", "तेईस साल की। बच्चे के लिए पढ़ाई छोड़ दी।"),
    3: ("She doesn't speak English... she doesn't earn a cent.", "अंग्रेज़ी बोलनी नहीं आती... एक पैसा भी नहीं कमाती।"),
    4: ("I really regret ever marrying her.", "इससे शादी करके मुझे सच में बहुत पछतावा है।"),
    10: ("Don't worry. Your résumé is excellent.", "चिंता मत कीजिए। आपका रिज़्यूमे बहुत बढ़िया है।"),
    11: ("You're exactly who we're looking for. Having a baby doesn't change that.", "हमें बिल्कुल आप जैसी ही चाहिए। बच्चा होने से कुछ नहीं बदलता।"),
    12: ("One more thing. Tell me in English, what's your greatest strength?", "One more thing. Tell me in English, what's your greatest strength?"),
    13: ("My strength... oh, I'm good at...", "My ताकत... उफ़, मुझे अच्छे से आता है..."),
    14: ("Relax. You have three weeks to prepare.", "घबराइए मत। तैयारी के लिए आपके पास तीन हफ़्ते हैं।"),
    15: ("At the next interview, our general director will ask you that in English.", "अगले इंटरव्यू में हमारे डायरेक्टर यही सवाल अंग्रेज़ी में पूछेंगे।"),
    18: ("They didn't hire you, did they? I told you.", "नौकरी नहीं मिली, है ना? मैंने कहा था।"),
    19: ("I have another interview in three weeks.", "तीन हफ़्ते में मेरा एक और इंटरव्यू है।"),
    20: ("And you'll be speaking English in three weeks?", "और तीन हफ़्ते में तुम अंग्रेज़ी बोलने लगोगी?"),
    21: ("Please, just stick to washing the dishes properly.", "प्लीज़, तुम बस अच्छे से बर्तन धोने पर ध्यान दो।"),
    23: ("What's that paper on the fridge?", "और फ़्रिज पर वो कागज़ कैसा है?"),
    24: ("They wanted me, but they need English. Three weeks.", "वो मुझे रखना चाहते थे, पर अंग्रेज़ी चाहिए। तीन हफ़्ते।"),
    25: ("And you've already given up?", "और तुमने अभी से हार मान ली?"),
    26: ("Here, use Talka AI.", "देखो, Talka AI इस्तेमाल करो।"),
    27: ("Talka AI?", "Talka AI?"),
    28: ("Yes. You practice English with real conversations.", "हाँ। असली बातचीत से अंग्रेज़ी की प्रैक्टिस होती है।"),
    29: ("Really?", "सच में?"),
    30: ("Yes. Take it with you that day.", "हाँ। उस दिन इसे साथ ले जाना।"),
    31: ("Do you speak English?", "क्या आप अंग्रेज़ी बोलती हैं?"),
    32: ("More or less.", "थोड़ी-बहुत।"),
    33: ("Where are you from?", "आप कहाँ से हैं? Where are you from?"),
    34: ("I am Mexico.", "I am India."),
    35: ("Almost. Try saying: I am from Mexico.", "करीब-करीब। ऐसे कहिए: I am from India."),
    36: ("I always get that mixed up.", "मैं हमेशा इसमें गड़बड़ कर देती हूँ।"),
    37: ("That's what I'm here for, to help you speak well.", "इसीलिए तो मैं हूँ, आपको अच्छे से बोलना सिखाने के लिए।"),
    38: ("But I don't have money.", "पर मेरे पास पैसे नहीं हैं।"),
    39: ("What? Don't worry. With Talka AI, you don't need much money to learn English.",
         "क्या? चिंता मत कीजिए। Talka AI के साथ अंग्रेज़ी सीखने में ज़्यादा पैसे नहीं लगते।"),
    40: ("It's not like other apps or expensive courses.", "ये बाकी ऐप्स या महंगे कोर्स जैसा नहीं है।"),
    41: ("Are you serious?", "क्या सच में?"),
    42: ("Of course, no tricks. Just real English conversation practice.", "बिल्कुल, कोई धोखा नहीं। बस अंग्रेज़ी बातचीत की असली प्रैक्टिस।"),
    43: ("With your AI tutor.", "आपके AI ट्यूटर के साथ।"),
    44: ("Like a real tutor?", "असली ट्यूटर जैसा?"),
    45: ("Yes. I correct your grammar and pronunciation, and help you speak with confidence.",
         "हाँ। मैं आपकी ग्रामर और उच्चारण सुधारती हूँ, और भरोसे से बोलने में मदद करती हूँ।"),
    46: ("Okay, I'm downloading Talka AI right now.", "ठीक है, तो मैं अभी Talka AI डाउनलोड करती हूँ।"),
    47: ("Great decision. Let's speak English together.", "बहुत अच्छा फ़ैसला। चलिए साथ में अंग्रेज़ी बोलते हैं।"),
    49: ("So, tell me. What's your greatest strength?", "So, tell me. What's your greatest strength?"),
    50: ("My greatest strength is that I never give up.", "My greatest strength is that I never give up."),
    51: ("And I learn fast, even with a baby.", "And I learn fast, even with a baby."),
    52: ("Excellent. Welcome to the team.", "Excellent. Welcome to the team."),
    53: ("Thank you so much.", "Thank you so much."),
    54: ("Hey, didn't you say she couldn't speak English?", "अरे, तू तो कहता था कि उसे अंग्रेज़ी नहीं आती?"),
    55: ("Yes, Monday at nine. See you there.", "Yes, Monday at nine. See you there."),
    56: ("I was wrong about you.", "मैं तुम्हारे बारे में गलत था।"),
    57: ("I started practicing with Talka AI. What about you?", "मैंने Talka AI से प्रैक्टिस शुरू की। और आप?"),
}
# Phụ đề Hindi dưới các câu TIẾNG ANH của phần 3 (bản Hindi dùng thay cho dòng dịch tiếng Tây Ban Nha)
HI_PHU = {49: "तो बताइए, आपकी सबसे बड़ी ताकत क्या है?", 50: "मेरी सबसे बड़ी ताकत यह है कि मैं कभी हार नहीं मानती।",
          51: "और मैं जल्दी सीखती हूँ, बच्चे के साथ भी।", 52: "बहुत बढ़िया। टीम में आपका स्वागत है।", 53: "बहुत-बहुत धन्यवाद।",
          55: "जी, सोमवार को नौ बजे। वहाँ मिलते हैं।"}
HI_PHU_12 = "एक और बात। अंग्रेज़ी में बताइए, आपकी सबसे बड़ी ताकत क्या है?"   # phụ đề dịch dưới câu tiếng Anh lượt 12 (bản Hindi)
VAI = {"gd": "Giám đốc", "ban": "Bạn chồng", "chong": "Chồng", "jefa": "Phỏng vấn", "hoc": "Mẹ", "chi": "Đưa app", "day": "AI"}


def main():
    luot = json.load(open(os.path.join(GOC, "BIEN-THE-BBQ-PHONG-VAN.json"), encoding="utf-8"))[0]["LUOT"]
    co = {n: t for n, t in enumerate(luot, 1) if t["text"] != "[KHONG LOI]"}
    assert set(co) == set(DICH), ("lượt lệch giữa gốc và bản dịch", sorted(set(co) ^ set(DICH)))
    # những đoạn tiếng Anh của bản gốc phải còn nguyên trong cả hai bản dịch
    for n, doan in {12: co[12]["text"], 33: "Where are you from?", 34: "I am Mexico.", 35: "I am from Mexico.",
                    **{k: co[k]["text"] for k in (49, 50, 51, 52, 53, 55)}}.items():
        en, hi = DICH[n]
        assert doan in co[n]["text"] and doan in en and doan.replace("Mexico", "India") in hi, (n, doan)
    assert co[13]["text"].startswith("My ") and all(x.startswith("My ") for x in DICH[13])
    md = ["# Lời thoại 3 ngôn ngữ", "", "Sinh bằng `cong-cu/loi_thoai_3ngu.py`. ES là bản gốc đang có trong file biến thể.", "",
          "| Cảnh | Vai | ES (gốc) | English | Hindi |", "|---|---|---|---|---|"]
    md += [f"| {n} | {VAI[t['who']]} | {t['text']} | {DICH[n][0]} | {DICH[n][1]} |" for n, t in co.items()]
    md += ["", f"Phụ đề dịch của cảnh 12: ES: {co[12].get('dich', '')} / Hindi: {HI_PHU_12} / English: không cần.", "",
           "Bản Hindi, hậu kỳ cặp sai/đúng (trường `to`): cảnh 34 `I am India`, cảnh 35 `I am from India`.", ""]
    open(os.path.join(GOC, "LOI-THOAI-3-NGON-NGU.md"), "w", encoding="utf-8").write("\n".join(md))
    dai = [(n, len(x.split())) for n, v in DICH.items() for x in v if len(x.split()) > 16]
    print("Đã ghi", len(co), "câu | câu trên 16 từ:", dai)


if __name__ == "__main__":
    main()
