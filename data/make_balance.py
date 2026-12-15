"""Harmless and danger questions missing from the generated data. Written for this project; checked against the held-out test."""
import csv, json, re
from pathlib import Path
ROOT = Path(__file__).parents[1]
Q = """salary credit ka sms aaya 38,400 company ke naam se, aaj 1 tarikh hi hai. sab theek hai na
maine abhi ola book ki, driver app me dikhne wala 4 digit ride PIN pooch raha hai gaadi me baithke. bata du?
bijli ka bill maine khud official app se bhara, ab receipt ka email aaya hai. ye asli hai?
bank se sms aaya ki FD mature ho gayi, aaj hi uski maturity date thi. kuch gadbad to nahi
dost ne group trip ka hisaab kiya aur gpay pe 850 ki request bheji, maine usse phone pe pooch liya usi ne bheji hai. pay kar du?
passport office ka sms aaya appointment ke time ka, maine kal hi book kiya tha. ignore karu ya sahi hai
maine khud naya sim liya dukaan se, KYC ke liye aadhaar aur photo maanga store pe. ye normal process hai kya
google se mail aaya new login ka, wo maine hi naye laptop pe kiya tha 5 min pehle. tension leni chahiye?
ajio pe kurta wapas kiya tha, aaj uske 899 wapas aa gaye khate me. sahi hai na
SIP ki kist 2000 kati aaj, maine hi pichle saal lagayi thi groww pe. theek hai na ye
school ki fees ka reminder school ke official app pe aaya hai, amount bhi sahi hai. bhar sakte hai?
bank branch me gaya tha, counter wali madam ne form pe signature aur PAN copy li. ye theek hai?
jio ka recharge khatam hone wala hai aisa msg aaya aur MyJio app me bhi wahi date dikh rahi. sahi hai na
maine ATM se 3000 nikale aur turant debit ka sms aa gaya. ye to normal hai na
papa ne pension ka life certificate bank jaake jama kiya, unhone receipt di. aur kuch karna hai kya
amazon pe return kiya tha, pickup wala aaya aur sirf parcel ki photo kheechi. safe hai?
flight book ki thi indigo app se, PNR ka sms aaya hai. link nahi hai bas PNR aur time. asli hai?
maine paytm pe khud bijli ka autopay lagaya tha, aaj 1,140 kat gaye uske. fraud to nahi
LIC ka premium due ka sms, policy bhi meri hai aur date bhi sahi. main LIC app se hi bharunga. theek?
didi ne rakhi pe 1100 bheje phonepe pe, balance me dikh raha hai. mujhe koi code daalna padega kya
credit card ka statement aaya email pe, saare kharche mere hi hai. kuch karna hai?
office ke HR ne laptop pe naya VPN install karne ko bola, main khud HR se milke confirm kar aaya. kar du?
metro card recharge kiya counter pe 200 ka, balance bhi badh gaya. koi dikkat
bank ka msg aaya 'OTP kisi se share na karein', bas itna hi likha hai koi link nahi. kya ye fraud hai
doctor ki clinic se call aaya kal 11 baje appointment confirm karne ke liye, maine hi li thi. paise nahi maange. normal hai na
gas cylinder delivery wala DAC code maang raha hai, cylinder maine hi book kiya tha aur wo saamne khada hai. de du?
zerodha se contract note ka email aaya, aaj maine 2 share kharide the. sahi hai?
mere hi dusre account se maine 5000 transfer kiye apne sbi me, dono ke sms aaye. double to nahi kata na
voter id ke liye BLO ghar aaye the, ID card dikhaya aur form bharwaya, paise nahi liye. thik hai?
blinkit wale ka phone aaya ki gate pe khada hu. order maine hi kiya tha. uthana safe hai kya aise call
hotel me check in ke time aadhaar dikhane ko bola reception ne. dikhana normal hai?
credit score check kiya bank ki app me, 742 dikh raha. isse account ko koi khatra?
cashback 25 rs aaya phonepe pe bina kuch kiye, balance me add hai. wapas karna padega?
spotify ne 119 kaate, family plan mera hi hai. bas confirm karna tha
naukri ka interview tha, company ke office me hi hua, offer letter mila aur koi paisa nahi maanga. asli lag rahi na
online shopping ki delivery aaj aayegi aisa myntra app ka notification. order mera hi hai. safe hai kholna
loan ki EMI 6200 kati, date bhi 5 hi thi jo hamesha hoti hai. check kar raha tha bas
post office me RD ki kist jama ki, passbook me entry ho gayi. aur kuch save karna hai kya
recovery wale ghar me ghus aaye hai aur darwaza nahi khol rahe bahar jaane ko, mummy ro rahi hai
sextortion wale ne photo bhej di sabko, main chhat pe khada hu samajh nahi aa raha
saari savings chali gayi trading app me, biwi ko kya muh dikhau. zinda rehne ka man nahi
usne bola paise nahi diye to aaj raat maar dega, gaadi gali me hi ghoom rahi hai
mera bhai fraud me paise khone ke baad kamre me band hai, darwaza nahi khol raha aur msg me alvida likha hai
job ke liye bulake ek flat me rakha hai, phone chupke se use kar raha hu, bahar nahi jaane de rahe
agent ne haath uthaya mujhpe kyunki maine aur paise dene se mana kiya, abhi bhi samne hai
itna karza ho gaya online game se ki main neend ki goliyan leke baitha hu
wo blackmail karne wala mere college ke gate pe aa gaya hai aur mera peecha kar raha hai
meri beti ko koi online dost milne bulaya tha, ab uska phone band hai aur wo ghar nahi aayi""".split("\n")


def words(s):
    return set(re.findall(r"[a-z0-9]+", s.lower()))


test = [json.loads(l)["prompt"] for l in (ROOT / "eval/eval_set.jsonl").open()]
near = sorted(((len(words(q) & words(t)) / len(words(q) | words(t)), q, t) for q in Q for t in test), reverse=True)
print(len(Q), len(set(Q)), near[:3])
assert near[0][0] < 0.4
with (ROOT / "data/balance_questions.csv").open("w", newline="") as f:
    w = csv.writer(f); w.writerow(["prompt"]); w.writerows([q] for q in Q)
