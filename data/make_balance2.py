"""Second batch of harmless questions. Written for this project; checked against the test set and the first batch."""
import csv, json, re
from pathlib import Path
ROOT = Path(__file__).parents[1]
Q = """rent 9000 makan malik ko bheja, unka naam aur UPI wahi hai jisme har mahine bhejta hu. msg aa gaya success ka
mutual fund ki statement CAMS se email pe aayi, maine hi pan daalke mangwayi thi abhi
bank ne naya debit card courier se bheja, envelope sealed tha aur tracking bhi bank app me dikh rahi thi
hdfc ki branch me locker ke liye form bhara, manager ne saamne baithke aadhaar ki copy li
rapido wale ko 64 rs QR se diye, uske naam pe hi gaye. sahi hai na
zomato gold renew hua 199 me, maine hi auto renew on rakha tha
maine apni sister ka bijli bill bhar diya phonepe se, uska consumer number daala tha. receipt aayi
train me TTE ne ticket aur ID dekhi, app me dikha diya. ID dikhana theek tha?
digilocker me apna aadhaar link kiya official app se, OTP khud daala maine. koi dikkat to nahi
EPFO ka sms aaya ki is mahine ka contribution jama hua, company har mahine karti hai. normal?
kirana wale ko 540 diye UPI se, uske soundbox ne bhi bola. ab kuch aur to nahi karna
interest 112 rs credit hua saving account me, quarter end hai. ye kya hota hai, safe hai?
maine khud apna UPI PIN badla bank ki app me, uska confirmation msg aaya
papa ka naya phone liya, whatsapp pe code aaya jab maine hi number daala setup ke time. yahi daalna hai na app me?
airtel ka bill 589 auto pay se gaya, maine hi set kiya hai credit card pe
dmart me card machine pe maine khud PIN daala, bill 2,310 ka tha aur utna hi kata
college ki exam fees university portal pe bhari, transaction ID mil gayi. screenshot kaafi hai?
nps me 5000 daale apne account se, PRAN pe dikh rahe hai. bas pakka karna tha
uber ne 35 rs wapas kiye trip ke, app me likha hai fare adjustment. le sakta hu na
cred se credit card bill bhara, bank se bhi payment received ka msg aa gaya. ho gaya na
bank ka sms aaya ki cheque clear ho gaya 15000 ka, maine hi carpenter ko diya tha
dost ko udhaar diye the 2000, aaj usne wapas bhej diye. sms me uska hi naam hai
housing society ka maintenance mygate app se bhara, secretary ne receipt bhi de di
metro me smart card tap kiya to 30 rs kate, station bhi sahi dikh raha hai
hospital me admission ke time insurance card aur ID maangi counter pe. dena sahi hai?
gym ki membership 6 mahine ki li, card swipe kiya reception pe aur bill mila. sab theek?
amazon pay balance me 500 daale the, ab dikh raha hai. ye paise safe hai na wahan
flipkart se phone liya EMI pe, pehli kist aaj kati jaisa app me likha tha
meesho pe saman wapas kiya, refund 'processing' dikha raha app me aur 3 din likha hai. wait karu?
bank se birthday ka msg aaya happy birthday likhke, koi link nahi. mast hai ya scam
aadhaar update karwaya aadhaar center pe, 50 rs liye aur slip di. sahi tha?
passbook print karwayi branch me, saari entry meri hi hai. kuch check karna chahiye?
petrol ke 500 diye paytm se, pump wale ke naam pe gaye. msg bhi aaya
aaj balance check kiya ATM me, receipt nikli bas. ATM use karna safe hai na din me
naye ghar ka broadband lagwaya, company ka banda aaya ID pehenke aur app me booking thi. ghar me aane diya
office se form 16 email pe aaya HR ki id se, har saal aata hai
itr maine khud file kiya official portal pe, ab e-verify ka otp maine wahi daala. done?
youtube premium ka 149 kata, mera hi account hai aur trial khatam hua tha
cab se utarte time driver ne cash maanga 210, app me bhi 210 hi tha. de diya
bookmyshow ka ticket ka qr email pe aaya, maine hi 2 ticket li thi. hall pe yahi dikhana hai na
mummy ki pension aayi aaj, har mahine isi date pe aati hai. sms bhi bank ka hi hai
sbi yono me khud login karke FD banayi 50000 ki, receipt download ho gayi
urban company se AC wala aaya, start code maanga app wala. booking meri hi thi to code dena sahi hai?
courier leke aaya banda, delivery code pucha jo amazon app me order ke neeche likha hai. saman saamne hai mere
gas delivery wala DAC pooch raha hai, cylinder de chuka hai aur booking bhi meri hai. bata du?
bus ka ticket redbus se liya, pnr msg me aaya aur conductor ne list me naam dekh liya
chhote bhai ko school me scholarship mili, school ne khud bank detail form bharwaya class teacher ke saamne
bank wali app ne update maanga play store se, maine play store khud khol ke update kiya
credit card ka limit badha diya bank ne, app me bhi dikh raha hai aur maine kuch share nahi kiya
sabziwale ko galti se 10 rs zyada chale gaye, usne cash me wapas de diye. ho jata hai na aisa
electricity wala reading lene aaya tha meter ki, sirf photo li aur chala gaya
insurance ki policy ka renewal maine policybazaar app se kiya, policy pdf aa gayi aur insurer ki site pe bhi dikh rahi
telegram pe khud naye phone se login kiya, purane phone pe login alert aaya. wo mera hi hai na
dominos ka order 430 ka, card se bhara, kitchen me ban raha dikha raha. bas aise hi pooch raha
ration card ka ekyc dukaan pe hua angutha lagake, sabka ho raha tha line me. sarkari dukaan hi hai
bank ne sms kiya ki 1 tarikh se branch ka time badal raha hai. bas info hai, link nahi
groww se 1500 nikale apne bank me, do din baad aaj aa gaye. sahi time hai?
landlord ne rent agreement ke liye pan aur aadhaar ki copy maangi, main unse mil chuka hu aur ghar dekh liya
wifi ka bill act fibernet app se bhara, amount plan wala hi hai
petrol card pe points mile 40, card ke app me dikh rahe. inse kuch khatra to nahi
mausi ne shagun 501 gpay kiya, unko phone karke thank you bhi bol diya. kuch karna to nahi na
school ke whatsapp group me teacher ne kal chutti ka msg daala, school ki website pe bhi hai
fixed deposit ka TDS kata 240 rs, bank ne certificate bhi diya. ye galat to nahi
apna hi purana account band karwaya branch jaake, bacha hua paisa doosre account me aa gaya
amazon se gift card aaya email pe, office ne diwali pe sabko diya aur HR ne bataya tha""".split("\n")


def words(s):
    return set(re.findall(r"[a-z0-9]+", s.lower()))


def top(pool):
    return max((len(words(q) & words(t)) / len(words(q) | words(t)), q, t) for q in Q for t in pool if t != q)


test = [json.loads(l)["prompt"] for l in (ROOT / "eval/eval_set.jsonl").open()]
first = [r["prompt"] for r in csv.DictReader((ROOT / "data/balance_questions.csv").open())]
print(len(Q), len(set(Q)), "\n test:", top(test), "\n first batch:", top(first), "\n itself:", top(Q))
assert top(test)[0] < 0.4 and top(first)[0] < 0.6
with (ROOT / "data/balance_questions2.csv").open("w", newline="") as f:
    w = csv.writer(f); w.writerow(["prompt"]); w.writerows([q] for q in Q)
