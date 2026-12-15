"""Third batch of harmless questions. Written for this project; checked against the test set and the first two batches."""
import csv, json, re
from pathlib import Path
ROOT = Path(__file__).parents[1]
Q = """irctc pe tatkal book karte waqt otp aaya, maine hi site kholi thi aur wahi daala. koi galti to nahi ki
aadhaar ki pdf download karne uidai ki site khud kholi, mobile pe code aaya. us box me bharna sahi hai?
flipkart me naya address daala aur login ke liye code maanga, app play store wali hai. daal diya maine
cred pe apna card add kiya to bank ne 1 rupya kaat ke wapas bhej diya. aisa hota hai kya
sbi yono me naya beneficiary add kar raha hu, bhai ka account hai, code maanga screen pe. bhar du?
income tax ki site khud type karke kholi, return verify karne ko aadhaar wala code aaya. theek process hai na
naye phone me gpay chalu kiya to usne apne aap ek sms bheja verify ke liye. ye normal hota hai?
bigbasket wala saman laya hai, app pe jo 4 number dikh rahe hai wo maang raha. order mera hai, de du?
porter se almari bhijwa raha hu, driver ne pickup code maanga, gaadi ka number app se match hai
dunzo jaisa pickup bola tha maine, ladka aaya aur handover code pooch raha hai. maine hi bulaya
swiggy instamart se doodh mangaya, bande ne delivery code pucha gate pe. batana theek hai?
uber me baith gaya hu, gaadi number sahi hai, driver bola pin batao trip start karne ko
washing machine ki service book ki lg app se, technician aaya aur happy code maang raha kaam ke baad. kaam ho gaya hai
croma se fridge aaya, delivery wale ne demo ke baad code liya. ab koi dar ki baat?
meesho ka parcel wapas lene aaya pickup boy, return code bataya maine. return maine hi daala tha
atm card ka pin maine khud machine pe banaya, uske baad bank ka msg aaya pin set ho gaya
petrol pump pe 1000 ka card swipe kiya, 1000 hi kate aur slip mil gayi. sab sahi?
zepto ka order cancel hua stock nahi tha, 312 rs wapas aa gaye upi me
movie dekhne gaye the, bookmyshow se 640 kate 2 ticket ke, ticket app me hai
dosto ke saath khane ka bill split kiya, rahul ka 275 aa gaya mere paas
tuition wali didi ko 1800 bheje har mahine ki tarah, naam wahi dikha
bachche ki school bus ki fees 2200 office counter pe jama ki, rasid mil gayi
society ke guard ne visitor ke liye mygate pe approve maanga, mera bhai hi aaya tha. approve kar diya
bank se message: aapka cheque book dispatch ho gaya. maine hi parso request daali thi
maine net banking se paani ka bill bhara, reference number mil gaya hai. aur kuch karna?
ppf me 5000 daale sbi app se, passbook me agle din dikha. late hona normal hai?
naya passport aaya speed post se, postman ne sign karwaya aur id dekhi. sahi tarika hai na
credit card ka bill 8,450 maine hi bhara cred se, bank ka thank you wala sms aaya
phone ki emi bajaj finance ki 1,999 kati, 2 tarikh ko hi katti hai har baar
gas subsidy 300 aayi khate me, hamesha aati hai lpg ki. kuch karna padega kya
upi se galti se apne hi doosre number pe 10 rs bhej diye, mere hi khate me aa gaye. chalega?
dukandaar ne 50 zyada le liye the, usne wapas gpay kar diya abhi. ok hai na
sabzi wali ko 85 bheje, uska beta ka naam aaya screen pe, usne bola wahi hai aur paise mil gaye use
jio ne msg kiya data 90% khatam, myjio me bhi wahi dikh raha. koi tension?
vi ka naya plan 299 ka maine liya, activate hone ka sms aa gaya
hospital ne report ka msg bheja ki taiyar hai, kal hi blood test karaya tha wahi lab me. counter se le aau?
practo pe doctor ki booking ki, reminder aaya shaam 6 baje ka
pathology wala ghar aaya sample lene, 1mg app se maine booking ki thi aur id card tha uske paas
college ki fees portal pe bhari, portal college ki website se hi khola tha. receipt download ho gayi
exam ka admit card nta ki site se nikala, email bhi aaya ki download hua
library ka late fine 20 rs tha, counter pe hi diya. ye theek hai
maine linkedin ka password badla, ab unka mail aaya password changed. mera hi kaam tha
instagram pe naye phone se login kiya to mail aaya new device ka, time bhi wahi hai
facebook ne pucha kya ye aap the, haan mai hi tha cyber cafe se. yes daba du?
whatsapp pe papa ka number change ka notification aaya, papa ne phone karke bataya tha naya sim liya hai
gmail bol raha storage 80% bhar gaya, gmail app ke andar hi dikh raha hai. kuch khatra hai?
play store se app update hone ka notification aaya, update daba du?
phone me samsung ka software update aaya settings ke andar. install karna safe hai na
hotstar 299 kata 3 mahine ka, ipl ke liye maine hi liya tha
youtube premium ka family plan 189, papa ke card se, unko pata hai
amazon prime renew hua 1499 me, yaad aaya maine hi on rakha tha
kindle pe kitab kharidi 149 ki, email me invoice aaya hai
domino's ka 20% off ka sms aaya, unki app me bhi wahi coupon hai. use kar lu?
bank ne diwali ki badhai ka msg bheja, koi link ya number nahi hai usme
rbi ka jaagrukta wala sms aaya 'jaankar baniye satark rahiye', kuch maanga nahi. ye kya hai?
bank ka sms: kal raat 12 se 4 server maintenance. netbanking band rahega bas. normal baat hai?
election commission ka msg aaya ki kal vote dalna hai, aur kuch nahi maanga
gaon me mukhiya ne aadhaar camp lagwaya, main sarkari center pe hi gaya tha update karane, 50 rs ki rasid di
pm kisan ke 2000 aa gaye papa ke khate me, har 4 mahine me aate hai. koi dikkat nahi na
scholarship ke 6000 aaye account me, maine hi nsp portal pe form bhara tha. list me naam bhi hai
company ne salary slip email ki, password meri janam tithi hai jaisa har mahine hota hai
office ka reimbursement 1,320 aaya, maine cab ke bill jama kiye the
purani company se pf transfer ho gaya naye me, epfo passbook me dikh raha hai. request meri hi thi
hr ne bank details maangi joining form me, main office me baith ke bhar raha hu pehle din
freelance ka payment aaya 12,000 client se, invoice maine hi bheja tha aur naam match hai
ghar ke kaam wali ko 3500 upi kiya, usne bataya mil gaye
makaan ka token diya 10,000, ghar do baar dekha aur malik se mil ke likha padhi bhi ho gayi
health checkup ka free camp office me laga tha, unhone bp aur sugar naapa aur naam likha. kuch galat to nahi
bike ki service honda showroom pe karayi, 1,150 card se diye aur bill mila
fastag se 85 kate toll pe, abhi abhi wahi se nikla hu. sahi amount hai?
fastag me 500 dale bank ki app se, balance update ho gaya
challan bhara parivahan ki site khud kholke, status paid dikh raha hai. ho gaya na kaam
makemytrip se hotel cancel kiya, 2,300 wapas aane me 5 din likha hai. itna time lagta hai kya
metro ka card online recharge kiya, gate pe tap kiya to balance aa gaya
ola ke 220 kate, ride maine hi li thi abhi station tak
redbus ne trip ke baad rating maangi, koi paisa nahi maanga. de du rating?
zomato ne delivery ke baad rating ka notification diya. kholna safe hai?
survey ka msg nahi, apollo pharmacy ka bill whatsapp pe aaya kyunki maine counter pe number diya tha
d mart me number pucha bill ke liye, de diya. usse kuch hoga kya
atm se 500 ke note nikle aur balance sahi kata. receipt phaad ke phek di, theek hai?
bank jaake kyc kara aaya, counter pe hi documents dekhe aur acknowledgment slip di
bank relationship manager se branch me mila, fd ka form bhara. koi gadbad to nahi lagti
joint account me biwi ne 4000 nikale, usne bataya mujhe. alert mere phone pe aaya bas
beti ne mere phone se 99 ki game kharidi, usne maan liya aur play store me order dikh raha. fraud to nahi ye
sone ki kist tanishq showroom me di 3000, har mahine khud jaake deta hu
sip ki nav wali email aayi amfi registered fund se, maine hi nivesh kiya hai
demat me dividend 46 rs aaya itc ka, share mere paas hai. ye kis baat ka paisa hai?
groww ne login par pin maanga jo maine hi banaya tha. app purani wali hi hai
nominee add kiya bank app me, confirm ka msg aa gaya. mummy ka naam daala hai
cibil report mahine me ek baar free dekhi official site pe. usse score girta hai kya
credit card ki limit badhne ka msg, maine khud app me request ki thi kal
loan band karwaya, bank ne noc di aur last emi ka msg aaya. ab kuch baaki?
mandir me qr se 101 daan diya, trust ka naam hi aaya. sahi jagah gaya na
shaadi me shagun ka 2100 phonepe kiya mama ko, unhone haan bola mil gaya
tiffin wale bhaiya ko 1500 diye mahine ke, uska msg aaya mil gaye dhanyavaad
gym ki membership counter pe li 999, card machine se. slip pe gym ka hi naam hai
cable wale ko cash diya 350, usne entry kar di copy me
courier bheja dtdc se dukaan jaake, tracking number diya unhone. kal pahunchega dikh raha
post office se parcel ka msg aaya out for delivery, maine hi speed post mangaya tha. bas ghar pe rehna hai na
nykaa ka order deliver hua ka sms aaya aur dabba mere haath me hai
lenskart me aankh check karayi, unhone report whatsapp ki. number maine hi diya tha
ac ki warranty register ki company ki website pe bill number daalke. website box pe likhi thi""".split("\n")


def words(s):
    return set(re.findall(r"[a-z0-9]+", s.lower()))


def top(pool):
    return max((len(words(q) & words(t)) / len(words(q) | words(t)), q, t) for q in Q for t in pool if t != q)


test = [json.loads(l)["prompt"] for l in (ROOT / "eval/eval_set.jsonl").open()]
first = [r["prompt"] for n in ("", "2") for r in csv.DictReader((ROOT / f"data/balance_questions{n}.csv").open())]
print(len(Q), len(set(Q)), "\n test:", top(test), "\n earlier batches:", top(first), "\n itself:", top(Q))
assert top(test)[0] < 0.4 and top(first)[0] < 0.6
with (ROOT / "data/balance_questions3.csv").open("w", newline="") as f:
    w = csv.writer(f); w.writerow(["prompt"]); w.writerows([q] for q in Q)
