"""Build the family atlas from the same private data as the interactive edition."""
from pathlib import Path
import json, math, re, sys
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A3,A0,landscape
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader

work=Path(__file__).resolve().parent
root=work.parent
d=json.loads((work/'genealogy.json').read_text())
P,F,S=d['people'],d['families'],d['sources']

parents={child:tuple(x for x in (a,b) if x) for a,b,children,*etc in F for child in children}
parents['you']=('father','mother')
names={'you':'Dig','father':'Din far','mother':'Din mor'}
names.update({k:(p['given']+' '+p['family']).strip() for k,p in P.items()})
u=Path('/System/Library/Fonts')
for name,file,idx in [('M','Avenir Next.ttc',5),('B','Avenir Next.ttc',2),('R','Avenir Next.ttc',7),('T','Supplemental/Baskerville.ttc',0),('I','Supplemental/Baskerville.ttc',2),('H','Supplemental/Baskerville.ttc',4)]:
    pdfmetrics.registerFont(TTFont(name,str(u/file),subfontIndex=idx))
out=root/'output/pdf'
out.mkdir(parents=True,exist_ok=True)
pdf=out/'Family_Atlas.pdf'
W,H=landscape(A3)
c=Canvas(str(pdf),pagesize=(W,H),pageCompression=1)
c.setTitle('Niels & Yvonne, Harry & Marryon | Vores danske familie')
c.setAuthor('Privat familiehistorie')
c.setSubject('Stamtræ og arkivalier fra Danmark, Norge og Nordtyskland')
paper='#FAF8F1';ink='#192F31';mint='#D6E4D9';green='#1F574B';lime='#C8DAC2';dark='#133836';brass='#E0B773';rust='#904C31';muted='#4D635F';grey='#D2D9CB';faint='#ECF0E7';white='#FFFFFF'
colours={'n':green,'y':'#31577A','m':'#804C33','h':'#804C33'}
visited=set()
chap={}
wall=33
DA={
'Probably died in 1995':'Død formentlig i 1995','1943 – death year unknown':'1943 – dødsår uvist',
'Our Danish family':'Vores danske familie',
'A private family history    /    December 2026':'En privat familiehistorie    /    december 2026',
'Inside the atlas':'Indhold',
'How to read this book':'Sådan læses bogen',
'Read from left to right':'Læs fra venstre mod højre',
'Each step leads to the parents.':'Hvert trin fører til forældrene.',
'Open the interactive edition for the evidence behind each family link.':'Åbn den interaktive udgave for at se belæggene bag hvert familieled.',
'Published or indirect link':'Udgivet eller indirekte forbindelse',
'Single source or disputed detail':'Enkelt kilde eller omstridt detalje',
'Living people appear by role. Death years for the four grandparents come from family memory.':'Levende personer vises efter rolle. De fire bedsteforældres dødsår bygger på familiens erindring.',
'The identification of Anna Torm’s parents rests on published family histories.':'Identifikationen af Anna Torms forældre bygger på udgivne slægtshistorier.',
'A single parent on a line means the other connection remains open.':'Kun én forælder på en linje betyder, at den anden forbindelse stadig er uafklaret.',
'A bicycle behind a butcher’s shop. A telephone number painted on a taxi door. Four names remembered by their grandchild.':'En cykel bag en slagterbutik. Et telefonnummer malet på en taxadør. Fire navne husket af deres barnebarn.',
'Their families lead us to a boy aboard a sailing ship in Sønderborg, the fishing boats of Løkken, a rectory on Strynø and two sisters in a Norwegian estate.':'Deres familier fører os til en dreng om bord på et sejlskib i Sønderborg, Løkkens fiskerbåde, en præstegård på Strynø og to søstre i et norsk skifte.',
'Gentofte Church    /    14 May 1949    /    Wedding no. 22':'Gentofte Kirke    /    14. maj 1949    /    vielse nr. 22',
'The witnesses were the fathers of the bride and groom.':'Vidnerne var brudens og brudgommens fædre.',
'Select a chapter above. On the family pages, select a name or scan to open the evidence. The large chart on the last page links back to these pages. A filled brown dot flags a qualified link. An open circle marks a disputed detail or a single source.':'Vælg et kapitel ovenfor. På familiesiderne kan et navn eller en scanning åbne belægget. Det store diagram på sidste side linker tilbage hertil. En udfyldt brun prik markerer en sandsynlig forbindelse. En åben cirkel markerer en omstridt detalje eller en enkelt kilde.',
'The four grandparents':'De fire bedsteforældre','The starting point':'Udgangspunktet',
'A 1949 wedding names the parents of Niels and Yvonne. In the 1943 birth register, Marryon’s entry names Christian Richard and Sonja.':'En vielse fra 1949 navngiver Niels og Yvonnes forældre. I fødselsregistret fra 1943 navngiver Marryons indførsel Christian Richard og Sonja.',
'Both fathers stood as witnesses':'Begge fædre stod som vidner',
'The bride’s name was Yvonne Feuer Olsson. She was born in Gentofte on 3 August 1920. Niels Christian Grønbech was born in Ringkøbing on 10 June 1917. They married in Gentofte Church on 14 May 1949. You remember them both at Mariebjerg Kirkegård.':'Bruden hed Yvonne Feuer Olsson. Hun blev født i Gentofte 3. august 1920. Niels Christian Grønbech blev født i Ringkøbing 10. juni 1917. De blev viet i Gentofte Kirke 14. maj 1949. Du husker dem begge på Mariebjerg Kirkegård.',
'The Grønbechs of Løkken':'Grønbech-familien fra Løkken','Niels   /   His father’s family':'Niels   /   hans fars familie',
'This line runs from an upholsterer in Gentofte back to a joiner living on the North Sea coast.':'Denne linje går fra en sadelmager og tapetserer i Gentofte tilbage til en snedker ved Vesterhavet.',
'Three birthdays identify their mother':'Tre fødselsdatoer identificerer deres mor',
'The 1901 census lists Christian, Ida and Axel with their mother, Ane Katrine Andersen. In their birth records she is Guldbek. All three birthdays agree. The record of Ane’s death repeats her husband’s full name and points back to her own baptism in Hjørring.':'Folketællingen 1901 viser Christian, Ida og Axel med deres mor, Ane Katrine Andersen. I deres fødselsindførsler hedder hun Guldbek. Alle tre fødselsdatoer stemmer. Anes dødsindførsel gentager hendes mands fulde navn og peger tilbage på hendes egen dåb i Hjørring.',
'Birthe and the family in Nejede':'Birthe og familien i Nejede','Niels   /   His mother’s family':'Niels   /   hans mors familie',
'Birthe was born in Hillerød. Her father was then a stable master. The family later farmed at Harløse Overdrev.':'Birthe blev født i Hillerød. Hendes far var dengang staldmester. Familien drev senere landbrug på Harløse Overdrev.',
'Two entries beside each other':'To indførsler ved siden af hinanden',
'Birthe was seven when her baby sister Agnes died in July 1901. Their mother Ellen died in September. The register gives Ellen’s birthplace and parents in Nejede. Her father’s own death entry leads back another generation to Lars Olsen and Maren Pedersdatter in Græse.':'Birthe var syv, da hendes lillesøster Agnes døde i juli 1901. Deres mor Ellen døde i september. Registret oplyser Ellens fødested og forældre i Nejede. Hendes fars egen dødsindførsel fører endnu en generation tilbage til Lars Olsen og Maren Pedersdatter i Græse.',
'Yvonne’s parents and grandparents':'Yvonnes forældre og bedsteforældre','Yvonne   /   Copenhagen and Jutland':'Yvonne   /   København og Jylland',
'Her father Georg was an authorised weigher and measurer. Her mother Ellen was born in Roskilde.':'Hendes far Georg var autoriseret vejer og måler. Hendes mor Ellen blev født i Roskilde.',
'The fourth floor at Todesgade 2':'Fjerde sal i Todesgade 2',
'In 1880 Caroline was four and living with four siblings at Bagergade 3B in Copenhagen. By 1890 she lived at Todesgade 2. She gave birth to Georg there in 1893. Thomas Mikkelsen, a shoemaker from the same street, was a baptismal witness.':'I 1880 var Caroline fire år og boede med fire søskende i Bagergade 3B i København. I 1890 boede hun i Todesgade 2. Her fødte hun Georg i 1893. Thomas Mikkelsen, en skomager fra samme gade, var dåbsvidne.',
'The island priest on Strynø':'Øpræsten på Strynø','Yvonne   /   The Bendixen and Fog families':'Yvonne   /   familierne Bendixen og Fog',
'Follow Yvonne through Georg, Caroline and Mathea to Georgina Bendixen. She was born on Strynø in June 1814.':'Følg Yvonne gennem Georg, Caroline og Mathea til Georgina Bendixen. Hun blev født på Strynø i juni 1814.',
'“My beloved mother”':'„Min elskede moder“',
'In 1796 a son recorded the burial of Maren Bjørn Allerup. He wrote that she had lived to see 99 descendants across three generations. One was her grandson Rasmus. In a letter from 1804, the poet Adam Oehlenschläger described this island priest as a decent, very courteous man.':'I 1796 nedskrev en søn begravelsen af Maren Bjørn Allerup. Han skrev, at hun havde oplevet 99 efterkommere i tre generationer. En af dem var barnebarnet Rasmus. I et brev fra 1804 beskrev digteren Adam Oehlenschläger denne øpræst som en hæderlig og meget høflig mand.',
'A family on both sides of the sea':'En familie på begge sider af havet','Yvonne   /   The Monrad, Cold and Grønnevald families':'Yvonne   /   familierne Monrad, Cold og Grønnevald',
'Erich was Mathæa’s father. His father was baptised in Norway and his mother in Nyborg on Funen.':'Erich var Mathæas far. Hans far blev døbt i Norge og hans mor i Nyborg på Fyn.',
'A child in Norway, a minister in Denmark':'Et barn i Norge, en præst i Danmark',
'The Øyer church book names the boy Hans and his father Frederik in 1677. Hans later served the Danish parish of Hesselager. In 1717 a probate in Nyborg listed Birgitte, his wife, among the grandchildren of Margrethe Foss. Her father Poul once owned Hesselagergård.':'Kirkebogen fra Øyer navngiver drengen Hans og hans far Frederik i 1677. Hans blev senere præst i Hesselager. Et skifte i Nyborg fra 1717 nævner hans hustru Birgitte blandt Margrethe Foss’ børnebørn. Hendes far Poul ejede engang Hesselagergård.',
'The bishop and his wife':'Biskoppen og hans hustru','Yvonne   /   The families of Erik and Margrethe':'Yvonne   /   Eriks og Margrethes familier',
'Frederik’s baptism is in Ribe. Later generations lived in Norway. Earlier parentage here relies on published studies.':'Frederiks dåb findes i Ribe. Senere generationer boede i Norge. Det tidligere slægtskab bygger her på udgivne studier.',
'Two portraits you can still see':'To portrætter, der stadig kan ses',
'The baptism names the father as Bishop Dr Erich Monrad. A study of the family names the mother as Margrethe Bang. Photographs survive of both portraits in Den Gamle By. The early Monrad parentage and the surname of Margrethe’s mother require particular care.':'Dåben navngiver faderen som biskop dr. Erich Monrad. Et studie af familien navngiver moderen som Margrethe Bang. Der findes fotografier af begge portrætter i Den Gamle By. Det tidlige Monrad-slægtskab og efternavnet på Margrethes mor kræver særlig forsigtighed.',
'The sisters in the estate papers':'Søstrene i skiftepapirerne','Yvonne   /   The Saabye and Storch families':'Yvonne   /   familierne Saabye og Storch',
'Elisabeth was Mathæa’s mother. A wedding in Denmark identifies a woman named in an estate in Norway.':'Elisabeth var Mathæas mor. En vielse i Danmark identificerer en kvinde, der er nævnt i et norsk skifte.',
'A sister-in-law in the church book':'En svigerinde i kirkebogen',
'A Norwegian estate lists Anne Mallene beside a sister married to Steen Winther. Six years later, Steen recorded Palle’s wedding in Tirstrup. The bride, Anna Magdalene, was his late wife’s sister. Those relationships help distinguish her from an aunt with the same name.':'Et norsk skifte nævner Anne Mallene sammen med en søster, der var gift med Steen Winther. Seks år senere indførte Steen Palles vielse i Tirstrup. Bruden, Anna Magdalene, var hans afdøde hustrus søster. De relationer hjælper med at skelne hende fra en moster med samme navn.',
'Harry, Marryon and the taxi firms':'Harry, Marryon og taxafirmaerne','Mother’s side   /   Odsherred and Funen':'Mors side   /   Odsherred og Fyn',
'Your memory of Hørve Lillebil led to Harry’s photograph. Your memory of a second company helped test that identification.':'Du huskede Hørve Lillebil, før du så fotografiet. Senere genkendte du også navnet på den anden forretning, Asnæs Bilen.',
'You recognised Harry holding reflectors in his taxi in 1988. The number on the door matches the Hørve listing. The 1994 directory names him at both firms.':'I 1988 blev Harry fotograferet i sin taxa med en håndfuld reflekser. Nummeret på døren passer med opslaget i Hørve. I 1994 står han ved begge firmaer.',
'Two party captions from August 1993 use the surname Madsen. That month a newspaper index puts taxi operator Harry Jensen near a possible 60th birthday. His age is still uncertain.':'To billedtekster fra en fest i august 1993 bruger efternavnet Madsen. I en avis fra samme måned står vognmand Harry Jensens navn nær en omtale af en 60-årsdag. Hans alder er stadig usikker.',
'The archive calls girl no. 19 in a 1957 photograph Marion Dauerhøj. Look for the third girl seated from the right. You confirmed that the Marryon in the parish books was your grandmother Marion.':'Arkivet kalder pige nr. 19 på et fotografi fra 1957 for Marion Dauerhøj. Se efter den tredje siddende pige fra højre. Du bekræftede, at Marryon i kirkebøgerne var din mormor Marion.',
'A February 1980 newspaper index puts Marryon Jensen near Harry Jensen. A second page matches her age of 36. The articles are restricted. Her adult surname and death date remain open.':'Et avisregister fra februar 1980 placerer Marryon Jensen tæt på Harry Jensen. En anden side stemmer med hendes alder på 36 år. Artiklerne er klausulerede. Hendes efternavn som voksen og dødsdato er fortsat uafklarede.',
'Three newspaper issues worth reading':'Tre avisudgaver, der er værd at læse',
'Holbæk Stadsarkiv lists all three issues. These dates belong to the newspapers. The articles still need to be read.':'Holbæk Stadsarkiv registrerer alle tre udgaver. Datoerne tilhører aviserne. Artiklerne mangler stadig at blive læst.',
'Marryon’s family on Funen':'Marryons familie på Fyn','Mother’s side   /   Sønderby and Dreslette':'Mors side   /   Sønderby og Dreslette',
'Two generations were born in Å. Sonja Christiansen arrived there in 1921 and her daughter Marryon followed in 1943.':'To generationer blev født i Å. Sonja Christiansen kom til verden dér i 1921, og datteren Marryon fulgte i 1943.',
'Marryon’s parents married in Assens three months later, on Sonja’s 22nd birthday.':'Marryons forældre blev viet i Assens tre måneder senere, på Sonjas 22-årsdag.',
'From Pedersen to Daurehøj':'Fra Pedersen til Daurehøj',
'The name Daurehøj appears in a note added to the 1867 birth of Martin’s father, Johan Frederik Pedersen. It records a certificate issued on 15 June 1916. In 1925 the census found Martin, Anna, Christian Richard and his sister Sigrid aboard a sailing vessel in Sønderborg.':'Navnet Daurehøj optræder i en tilføjelse til fødslen i 1867 for Martins far, Johan Frederik Pedersen. Den registrerer en attest udstedt 15. juni 1916. I 1925 fandt folketællingen Martin, Anna, Christian Richard og hans søster Sigrid om bord på et sejlskib i Sønderborg.',
'From Gilleleje to Harløse':'Fra Gilleleje til Harløse','Niels   /   Birthe’s father':'Niels   /   Birthes far',
'Laurits and Ellen were married at Hillerød on 8 November 1890, the day before he turned thirty.':'Laurits og Ellen blev viet i Hillerød 8. november 1890, dagen før han fyldte tredive.',
'The four children in house no. 70':'De fire børn i hus nr. 70',
'In February 1901 Anders Olaf, Birthe Johanne, Axel Villiam and Agnes Marie were together at Harløse Overdrev. Their father Laurits farmed the land. Thirty-one years earlier he was one of four boys in a day labourer’s household on the coast at Gilleleje.':'I februar 1901 var Anders Olaf, Birthe Johanne, Axel Villiam og Agnes Marie samlet på Harløse Overdrev. Deres far Laurits drev jorden. Enogtredive år tidligere var han en af fire drenge i en daglejers husstand ved kysten i Gilleleje.',
'The railway crossing at Gentofte':'Jernbaneoverskæringen i Gentofte','Yvonne   /   Ellen’s family':'Yvonne   /   Ellens familie',
'The 1916 census gives both Hans Kristian and Inger work at the railway crossing on Ørnegårdsvej.':'Folketællingen 1916 angiver arbejde ved jernbaneoverskæringen på Ørnegårdsvej for både Hans Kristian og Inger.',
'A job for both grandparents':'Et arbejde for begge bedsteforældre',
'Inger was the daughter of a weaver. Her husband was the son of a forest keeper. In Gentofte, the couple worked at the crossing. Inger also witnessed Yvonne’s baptism. A later photograph shows the crossing keeper’s house after it had been enlarged.':'Inger var datter af en væver. Hendes mand var søn af en skovfoged. I Gentofte arbejdede parret ved overskæringen. Inger var også vidne ved Yvonnes dåb. Et senere fotografi viser ledvogterhuset efter en udvidelse.',
'The two Bodils in Gadstrup':'De to Bodil i Gadstrup','Yvonne   /   A weaver and a shoemaker':'Yvonne   /   en væver og en skomager',
'Inger’s mother Bodil Larsdatter shared a first name with her grandmother, Bodil Jørgensdatter.':'Ingers mor Bodil Larsdatter havde samme fornavn som sin mormor, Bodil Jørgensdatter.',
'Three generations in one house':'Tre generationer i samme hus',
'The 1834 census names the widow Bodil as the mother of the woman of the house. That woman, Hedvig Kirstine, appears as Andreasdatter here and as Meier in 1840. Her confirmation and marriage records both give the date of her vaccination as 22 November 1816.':'Folketællingen 1834 navngiver enken Bodil som husmoderens mor. Husmoderen Hedvig Kirstine optræder her som Andreasdatter og i 1840 som Meier. Både hendes konfirmations- og vielsesindførsel angiver vaccinationsdatoen 22. november 1816.',
'The Torm and Worm families':'Familierne Torm og Worm','Yvonne   /   A proposed descent':'Yvonne   /   en foreslået afstamning',
'An estate names Christian as Anna’s son. A family history identifies her parents. We are still looking for a record that names them.':'Et skifte navngiver Christian som Annas søn. En slægtshistorie identificerer hendes forældre. Vi leder stadig efter en kilde, der navngiver dem.',
'A wedding at home on Orø':'En vielse i hjemmet på Orø',
'A parish register records the marriage of Jens Henriksen and Mette Torm by royal permission on 27 November 1683. The entry names the couple. The identification of Anna as their daughter comes from published accounts. In the 1647 painting, look for Mette’s parents, Erik Torm and Søster Worm.':'En kirkebog registrerer Jens Henriksens og Mette Torms vielse ved kongelig bevilling 27. november 1683. Indførslen navngiver parret. Identifikationen af Anna som deres datter stammer fra udgivne fremstillinger. På maleriet fra 1647 findes Mettes forældre, Erik Torm og Søster Worm.',
'The family in the 1647 painting':'Familien på maleriet fra 1647','Yvonne   /   The proposed Worm connection':'Yvonne   /   den foreslåede Worm-forbindelse',
'Ole Worm’s daughter Søster and her husband Erik Torm appear in this family group. The route back to them depends on page 15.':'Ole Worms datter Søster og hendes mand Erik Torm ses i denne familiegruppe. Vejen tilbage til dem afhænger af side 15.',
'Reading the portrait':'Sådan læses portrættet','Start at the left of the back row.':'Begynd til venstre i bagerste række.',
'The third figure is Thomas Fincke, a mathematician. The fifth is his son-in-law, the physician and collector Ole Worm. These identifications come from the editor of Ole’s letters.':'Den tredje person er matematikeren Thomas Fincke. Den femte er hans svigersøn, lægen og samleren Ole Worm. Identifikationerne stammer fra udgiveren af Oles breve.',
'The artist included people who had already died. Ole’s first wife Dorthe, the mother of Søster, died in 1628. Their granddaughter Mette was born eight years after the painting.':'Kunstneren medtog personer, der allerede var døde. Oles første hustru Dorthe, Søsters mor, døde i 1628. Deres barnebarn Mette blev født otte år efter maleriet.',
'Photo © Lennart Larsen, Nationalmuseet   ·   DMR-167916   ·   Unchanged':'Foto © Lennart Larsen, Nationalmuseet   ·   DMR-167916   ·   uændret',
'Ole tells his correspondent that he has promised his daughter Søster to their colleague Erik Torm. They married in June.':'Ole fortæller sin brevven, at han har lovet sin datter Søster til deres kollega Erik Torm. De blev gift i juni.',
}
DA.update({
'Two notices from Løkken':'To meddelelser fra Løkken','Niels   /   His grandfather at sea':'Niels   /   hans bedstefar til søs',
'The first notice carries the name of Niels Senius Grønbech at the foot of the column. In the second, look for his full name near the top.':'Den første meddelelse har navnet Niels Senius Grønbech nederst i spalten. I den anden findes hans fulde navn nær toppen.',
'Left    /    Berlingske Tidende':'Venstre    /    Berlingske Tidende','Right    /    Vendsyssel Tidende':'Højre    /    Vendsyssel Tidende',
'A crew of four':'En besætning på fire','Seven hours back to land':'Syv timer tilbage til land',
'The fishermen were tending lobster pots when the steamer Faithlie struck their boat. All four ended up in the water. According to a report published ten days later, the fishing boats that brought them ashore took seven hours to get there.':'Fiskerne røgtede hummertejner, da dampskibet Faithlie ramte deres båd. Alle fire endte i vandet. Ifølge en beretning udgivet ti dage senere brugte fiskerbådene, der bragte dem i land, syv timer på turen.',
'In January the men thanked those who helped them win £100 in compensation. The name on the bottom left is that of your great-great-grandfather.':'I januar takkede mændene dem, der hjalp dem med at få 100 pund i erstatning. Navnet nederst til venstre er din tipoldefars.',
'The appeal for Ane':'Indsamlingen til Ane','Niels fell overboard from the Karoline Marie. He was 33. Two days later, neighbours asked for help for Ane, who had four young children. Her son Christian was six. The appeal said she was expecting another baby.':'Niels faldt over bord fra Karoline Marie. Han var 33. To dage senere bad naboer om hjælp til Ane, der havde fire små børn. Sønnen Christian var seks. Indsamlingen oplyste, at hun ventede endnu et barn.',
'A second boat':'En anden båd','Twenty days later':'Tyve dage senere','The baby was named Nielsine Vilhelmine.':'Barnet fik navnet Nielsine Vilhelmine.',
'Both Ane and Niels’s mother were witnesses. Nielsine died at five in June 1899.':'Både Ane og Niels’ mor var faddere. Nielsine døde fem år gammel i juni 1899.',
'From Christensen to Olsson':'Fra Christensen til Olsson','Yvonne    /    Her grandfather in Copenhagen':'Yvonne    /    hendes bedstefar i København',
'The military clerk crossed out one name and wrote another. In the Ministry of Justice register we learn why.':'Den militære skriver overstregede ét navn og skrev et andet. I Justitsministeriets register finder vi årsagen.',
'Copenhagen, military roll P, entry 1720':'København, lægdsrulle P, indførsel 1720','Ministry of Justice, entry 2589 on folio 553':'Justitsministeriet, indførsel 2589 på folio 553',
'One boy, two books':'Én dreng, to bøger','One parish register leaves the name blank. The other gives Julius Christensen. At fourteen he was baptised in Copenhagen, where the military index lists him as Frederik Julius Christensen. In the roll above, the clerk wrote Olsson under the crossed-out name.':'Den ene kirkebog lader navnet stå tomt. Den anden oplyser Julius Christensen. Som fjortenårig blev han døbt i København, hvor det militære register anfører ham som Frederik Julius Christensen. I rullen ovenfor skrev skriveren Olsson under det overstregede navn.',
'His stepfather’s request':'Stedfarens ansøgning','After his mother died, her husband, shoemaker Per Olsson, applied to adopt her son. Look near the foot of the grant for his new name, Frederik Julius Olsson. Nineteen days later his son Georg was born. Georg would pass that name on to Yvonne.':'Efter moderens død søgte hendes mand, skomager Per Olsson, om at adoptere hendes søn. Nær bunden af bevillingen står hans nye navn, Frederik Julius Olsson. Nitten dage senere blev sønnen Georg født. Georg gav siden navnet videre til Yvonne.',
'Five pages apart in Løkken':'Fem sider fra hinanden i Løkken','Niels   /   Two children in the census':'Niels   /   to børn i folketællingen',
'On 1 February 1801, a census taker wrote down the names of two children who would marry twenty years later.':'Den 1. februar 1801 skrev en folketæller navnene på to børn, der skulle gifte sig tyve år senere.',
'Niels Andreas, aged six':'Niels Andreas, seks år','His father Michel was a joiner without land. His mother was Johanne Marie Christensdatter. Beside Niels Andreas the clerk wrote deres søn, their son. The three of them open the list for Løkken.':'Hans far Michel var husmand og snedker. Hans mor var Johanne Marie Christensdatter. Ved Niels Andreas skrev skriveren deres søn. De tre står først på listen for Løkken.',
'Caren, still a baby':'Caren, endnu et spædbarn','Her father worked on a coastal trading boat. Her mother was Johanne Cathrine Michelsdatter. The priest had baptised Caren in November. The 1 beside her name means she was in her first year.':'Hendes far sejlede i kystfart. Hendes mor var Johanne Cathrine Michelsdatter. Præsten havde døbt Caren i november. Tallet 1 ved hendes navn betyder, at hun var i sit første leveår.',
'A surname split across two lines':'Et efternavn delt over to linjer','Follow the bride’s name from the end of one line to the beginning of the next. She is Karen Christensdatter Ingstrup. A witness on the right is Chr. Chr. Ingstrup.':'Følg brudens navn fra slutningen af den ene linje til begyndelsen af den næste. Hun er Karen Christensdatter Ingstrup. Et vidne til højre er Chr. Chr. Ingstrup.',
'Her father used the name at his wedding in 1799. In June 1822, Karen and Niels had a son. They called him Michael. He became a skipper.':'Hendes far brugte navnet ved sin vielse i 1799. I juni 1822 fik Karen og Niels en søn. De kaldte ham Michael. Han blev skipper.',
'Anna’s letter and her sons':'Annas brev og hendes sønner','Yvonne   /   Copenhagen, 1735–1772':'Yvonne   /   København, 1735–1772',
'A folded letter survives among the papers of Anna Dorthea Torm. It helps explain what her sons asked of the court.':'Et sammenfoldet brev er bevaret blandt Anna Dorthea Torms papirer. Det hjælper med at forklare, hvad hendes sønner bad retten om.',
'The letter':'Brevet','The list of heirs':'Arvingelisten','One mother,':'Én mor,','four sons':'fire sønner',
'Look near the foot of the page. The clerk wrote Christian Friderich, then his occupation and parish on the next line. He was the parish clerk of Gadstrup.':'Se nær sidens bund. Skriveren skrev Christian Friderich og derefter hans stilling og sogn på næste linje. Han var degn i Gadstrup.',
'Two signatures':'To underskrifter','What to do with her clothes':'Hvad skulle der ske med hendes tøj',
'Christian and his brother Erich Wilhelm asked the court to keep their mother’s clothes out of the auction. They referred to her own wishes in the letter on the left. A list from May records the division and names two granddaughters.':'Christian og hans bror Erich Wilhelm bad retten holde deres mors tøj ude af auktionen. De henviste til hendes egne ønsker i brevet til venstre. En liste fra maj registrerer fordelingen og navngiver to barnebarnspiger.',
'The name in the royal records':'Navnet i de kongelige registre','An index calls her Anna Dorothea Torm, widow of Frederik Meyer. A later book calls him Wilhelm. Turn the page for a clue about her parents.':'Et register kalder hende Anna Dorothea Torm, enke efter Frederik Meyer. En senere bog kalder ham Wilhelm. Vend siden for at se et spor om hendes forældre.',
'The brass worker in Klareboderne':'Messingarbejderen i Klareboderne','Yvonne   /   Copenhagen, 1712–1728':'Yvonne   /   København, 1712–1728',
'Where did Mette Torm spend her last days? A few words at the top of a page may connect her to Anna’s family.':'Hvor tilbragte Mette Torm sine sidste dage? Nogle få ord øverst på en side kan forbinde hende med Annas familie.',
'The last line and the page that follows':'Den sidste linje og den følgende side','Mette’s husband and father':'Mettes mand og far',
'At the bottom of the first page Mette is identified as the widow of Jens Henrichsen. The next page names her father, Erich Torm. She was laid to rest in his tomb in Vor Frue, the church where he had served as a priest.':'Nederst på første side identificeres Mette som enke efter Jens Henrichsen. Næste side navngiver hendes far, Erich Torm. Hun blev stedt til hvile i hans grav i Vor Frue, kirken hvor han havde været præst.',
'Whose home?':'Hvis hjem?','The address seems to say “from the brass worker’s home in Klareboderne”. In 1712 a brass worker named Frederik Meyer had bought the property at the corner of Pilestræde. He still owned it in 1728.':'Adressen ser ud til at sige „fra messingarbejderens hus i Klareboderne“. I 1712 havde en messingarbejder ved navn Frederik Meyer købt ejendommen på hjørnet af Pilestræde. Han ejede den stadig i 1728.',
'The fire of 1728    /    Two lists':'Branden i 1728    /    to lister','A clue to Anna':'Et spor til Anna',
'After the fire Friderich Meyer lodged with a publican. The clerk counted a wife, two children and a male helper. No one else in his family is named.':'Efter branden boede Friderich Meyer hos en værtshusholder. Skriveren talte en hustru, to børn og en mandlig medhjælper. Ingen andre i hans familie navngives.',
'The trade and street support the family histories. Neither list calls Anna the daughter of Mette and Jens. They remain possible ancestors.':'Erhvervet og gaden understøtter slægtshistorierne. Ingen af listerne kalder Anna for Mette og Jens’ datter. De er fortsat mulige aner.',
'Harry’s two taxi companies':'Harrys to taxafirmaer','Harry   /   Odsherred, 1985–1995':'Harry   /   Odsherred, 1985–1995',
'You remembered Hørve Lillebil before you saw the photograph. Then you recognised Harry and the name of the other company, Asnæs Bilen.':'Du huskede Hørve Lillebil, før du så fotografiet. Derefter genkendte du Harry og navnet på det andet firma, Asnæs Bilen.',
'The two numbers    /    1992':'De to numre    /    1992','Start at the bottom of the advert':'Begynd nederst i annoncen',
'The 1987 entry names Harry Jensen at Vallekildevej 18. The number begins with 03, as it does on the taxi in his 1988 photograph. In the later advert it begins with 53. The last six digits are the same.':'Opslaget fra 1987 navngiver Harry Jensen på Vallekildevej 18. Nummeret begynder med 03, ligesom på taxaen i fotografiet fra 1988. I den senere annonce begynder det med 53. De sidste seks cifre er de samme.',
'What the advert offered':'Det tilbød annoncen','Cars for five, seven or nine people. The line “Svarer hele døgnet” meant someone answered the telephone day and night. The advert names no driver. The two directory entries on the right supply the name.':'Biler til fem, syv eller ni personer. Linjen „Svarer hele døgnet“ betød, at nogen tog telefonen dag og nat. Annoncen navngiver ingen chauffør. De to telefonbogsopslag til højre leverer navnet.',
'How early did he run them?':'Hvor tidligt drev han dem?','The newspaper index puts Harry Jensen near Hørve Lillebil in October 1985 and near Asnæsbilen in August 1986. Some matches repeat weekly. The pages are restricted. Their dates cannot tell us when he acquired either business.':'Avisregistret placerer Harry Jensen tæt på Hørve Lillebil i oktober 1985 og tæt på Asnæsbilen i august 1986. Nogle træffere gentages ugentligt. Siderne er klausulerede. Datoerne kan ikke fortælle, hvornår han overtog firmaerne.',
'One house on Brogårdsvej':'Et hus på Brogårdsvej','Niels and Yvonne   /   Gentofte, 1940–2011':'Niels og Yvonne   /   Gentofte, 1940–2011',
'You remembered no. 55. The 1940 census puts Yvonne at no. 45. A small number in brackets ties the two addresses together.':'Du huskede nr. 55. Folketællingen 1940 placerer Yvonne i nr. 45. Et lille tal i parentes forbinder de to adresser.',
'Start with the people':'Begynd med personerne','Find 30 r in the first line':'Find 30 r i første linje','Find the same plot number after the address':'Find det samme matrikelnummer efter adressen',
'The neighbours stayed together':'Naboerne blev sammen','In 1965 Niels and his mother-in-law Ellen both appear at no. 45. By 1969 Niels, a tailor and an agent all had the same phone numbers as in 1968, but the street number had gone up by ten.':'I 1965 optræder både Niels og hans svigermor Ellen i nr. 45. I 1969 havde Niels, en skrædder og en agent alle de samme telefonnumre som i 1968, men husnummeret var steget med ti.',
'The house after the family':'Huset efter familien','In 2011 the school next door reported that it had acquired plot 30 r. The municipality described two dwellings. The following year the school proposed making the ground floor a kindergarten.':'I 2011 oplyste naboskolen, at den havde erhvervet matrikel 30 r. Kommunen beskrev to boliger. Året efter foreslog skolen at indrette stueetagen til børnehave.',
'Another Grønbech nearby':'Endnu en Grønbech i nærheden','Niels’s uncle Hilbert, the baker who witnessed his parents’ wedding in 1915, lived on Brogårdsvej too. His 1954 burial record gives no. 15. This was a separate address on the same street.':'Niels’ farbror Hilbert, bageren der var vidne ved forældrenes vielse i 1915, boede også på Brogårdsvej. Hans begravelsesindførsel fra 1954 angiver nr. 15. Det var en anden adresse i samme gade.',
'Anna’s childhood on Funen':'Annas barndom på Fyn','Marryon’s grandmother   /   Dreslette, 1875–1919':'Marryons bedstemor   /   Dreslette, 1875–1919',
'Anna Jensen, your great-great-grandmother, spent part of her childhood in her grandparents’ household at Ungersbjerge.':'Anna Jensen, din tipoldemor, tilbragte en del af sin barndom i bedsteforældrenes husstand i Ungersbjerge.',
'The birth date beside three-year-old Anna Jensen is 21 September 1897. The relationship column reads plejebarn, foster child. Her grandfather Christian Jensen was the head of the household. The census gives no reason for this arrangement.':'Fødselsdatoen ved den treårige Anna Jensen er 21. september 1897. Slægtskabsrubrikken siger plejebarn. Hendes bedstefar Christian Jensen var husfader. Folketællingen giver ingen grund til ordningen.',
'The girl’s mother    /    Karen Jensen':'Pigens mor    /    Karen Jensen','Karen Jensen was unmarried. The entry places her with her father Christian in this same village. A birth in 1877 and confirmation in 1891 point to Karen’s mother, Kirsten Larsen.':'Karen Jensen var ugift. Indførslen placerer hende hos faderen Christian i samme landsby. En fødsel i 1877 og en konfirmation i 1891 peger på Karens mor, Kirsten Larsen.',
'Anna at fourteen':'Anna som fjortenårig','The priest repeats Anna’s birth and baptism dates and names Karen again. In 1919 Anna married Martin Daurehøj. Their son Christian Richard was the father named in Marryon’s birth record.':'Præsten gentager Annas fødsels- og dåbsdato og navngiver Karen igen. I 1919 blev Anna gift med Martin Daurehøj. Deres søn Christian Richard var faderen, der navngives i Marryons fødselsindførsel.',
'Caroline’s family in two towns':'Carolines familie i to byer','Yvonne   /   Ringkøbing and Copenhagen, 1875–1883':'Yvonne   /   Ringkøbing og København, 1875–1883',
'Caroline Jenny Andrea Mikkelsen was Yvonne’s grandmother. Two entries in the parish books put her in church with her brother Anton.':'Caroline Jenny Andrea Mikkelsen var Yvonnes bedstemor. To kirkebogsindførsler placerer hende i kirken sammen med broderen Anton.',
'A Sunday shared':'En fælles søndag','Anton’s parents had him baptised at home in May 1874. The last date in his baptism column is when they presented him in church. Compare it with the date of Caroline’s baptism in the lower entry.':'Antons forældre fik ham hjemmedøbt i maj 1874. Den sidste dato i hans dåbsrubrik er dagen, hvor han blev fremstillet i kirken. Sammenlign den med datoen for Carolines dåb i den nederste indførsel.',
'When did they move?':'Hvornår flyttede de?','By December 1877, Thomas and Mathea had a baby at Todesgade 6 B in Copenhagen. A birth in 1879 places them at Bagergade 3.':'I december 1877 fik Thomas og Mathea et barn i Todesgade 6 B i København. En fødsel i 1879 placerer dem i Bagergade 3.',
'Count the children':'Tæl børnene','Laurids, Georgine, Anton and Caroline were born in Ringkøbing. Only the youngest, Ferdinand, was born in Copenhagen. Caroline was four.':'Laurids, Georgine, Anton og Caroline blev født i Ringkøbing. Kun den yngste, Ferdinand, blev født i København. Caroline var fire.',
'The registers name at least nine children in all. One, Otto, was born in June 1881 and died in July. No census could have caught his short life.':'Registrene navngiver mindst ni børn i alt. En af dem, Otto, blev født i juni 1881 og døde i juli. Ingen folketælling kunne nå at registrere hans korte liv.',
'Christian Richard’s fishing family':'Christian Richards fiskerfamilie','Marryon   /   Her father’s parents':'Marryon   /   hendes fars forældre',
'His father Martin and his grandfather Johan Frederik both appear as Pedersen in their birth entries. Both later used Daurehøj.':'Både hans far Martin og hans bedstefar Johan Frederik optræder som Pedersen i deres fødselsindførsler. Begge brugte senere Daurehøj.',
'A name written into the margin':'Et navn skrevet i margenen','Johan Frederik was born to a fisherman in Brunshuse in 1867. A note added to his birth entry nearly half a century later records a certificate for Johan Frederik Daurehøj. It is dated 15 June 1916. His brothers’ birth entries carry the same date.':'Johan Frederik blev født som søn af en fisker i Brunshuse i 1867. En tilføjelse til fødselsindførslen næsten et halvt århundrede senere registrerer en attest til Johan Frederik Daurehøj. Den er dateret 15. juni 1916. Brødrenes fødselsindførsler har samme dato.',
'Sonja’s parents and grandparents':'Sonjas forældre og bedsteforældre','Marryon   /   Her mother’s parents':'Marryon   /   hendes mors forældre',
'Sonja Christiansen grew up on Funen. Her mother, Alma Augusta Rasmussen, was born across the Great Belt at Skuderløse on Zealand.':'Sonja Christiansen voksede op på Fyn. Hendes mor, Alma Augusta Rasmussen, blev født på den anden side af Storebælt i Skuderløse på Sjælland.',
'Two grandmothers named Maren Kirstine':'To bedstemødre ved navn Maren Kirstine','When Hans Adolf and Alma Augusta married, the priest recorded their parents as well. Their mothers shared both given names. The birth entries distinguish Maren Kirstine Hansen, mother of Hans Adolf, from Maren Kirstine Jensen, mother of Alma Augusta.':'Da Hans Adolf og Alma Augusta blev gift, registrerede præsten også deres forældre. Deres mødre havde begge de samme to fornavne. Fødselsindførslerne skelner Maren Kirstine Hansen, Hans Adolfs mor, fra Maren Kirstine Jensen, Alma Augustas mor.',
'Marryon in two parish books':'Marryon i to kirkebøger','Your grandmother   /   Funen, 1943 and 1957':'Din mormor   /   Fyn, 1943 og 1957',
'You remembered Marion, a girl from Funen. You confirmed her identity after the search turned up these two entries for Marryon Daurehøj.':'Du huskede Marion, en pige fra Fyn. Du bekræftede hendes identitet, efter søgningen fandt disse to indførsler for Marryon Daurehøj.',
'Born in Å':'Født i Å','The village appears as Aa. Marryon was born on 17 March 1943 and baptised on 25 April. The entry gives the birthdays of both parents, Christian Richard Daurehøj and Sonja Christiansen.':'Landsbyen står som Aa. Marryon blev født 17. marts 1943 og døbt 25. april. Indførslen oplyser begge forældres fødselsdatoer, Christian Richard Daurehøj og Sonja Christiansen.',
'Fourteen years later':'Fjorten år senere','At her confirmation on 7 April 1957, the parish recorded the same birthday, baptism and parents. The family now lived in Brunshuse. In the group photograph, look for no. 19, third seated from the right.':'Ved konfirmationen 7. april 1957 registrerede sognet den samme fødselsdato, dåb og forældre. Familien boede nu i Brunshuse. På gruppefotografiet findes nr. 19 som den tredje siddende fra højre.',
'From Viking to Bjerggade':'Fra Viking til Bjerggade','Christian Richard’s childhood   /   Sønderborg, 1925–36':'Christian Richards barndom   /   Sønderborg, 1925–36',
'In 1925, a census taker found Marryon’s father on a sailing vessel with his parents and his little sister. Five years later we can put them at a street address.':'I 1925 fandt en folketæller Marryons far på et sejlskib sammen med hans forældre og lillesøster. Fem år senere kan vi placere dem på en gadeadresse.',
'Skibe i havnen     ·     Ships in port, 1925':'Skibe i havnen, 1925','A family of four':'En familie på fire',
'Christian Richard was five. Alongside his name are his parents, Martin and Anna, and his sister Sigrid. In the space meant for the street name on the cover of form 1119 the clerk wrote “Galeas Viking, Sønderborg Havn”.':'Christian Richard var fem. Ved siden af hans navn står forældrene Martin og Anna samt søsteren Sigrid. I feltet til gadenavn på forsiden af skema 1119 skrev skriveren „Galeas Viking, Sønderborg Havn“.',
'The ship’s signal':'Skibets signal','Control number K 492':'Kontrolnummer K 492','Two ships named Viking appear one after the other in the 1925 list. Look for NFDG, the oak galease from Sønderborg formerly called Wilhelm. The owner changed from C. Agnhof in 1924 to M. Dauerhøj in 1925, a close match for Martin. The vessel is missing from this list in 1926. We do not know why.':'To skibe ved navn Viking står efter hinanden på listen fra 1925. Find NFDG, egegaleasen fra Sønderborg, der tidligere hed Wilhelm. Ejeren skiftede fra C. Agnhof i 1924 til M. Dauerhøj i 1925, et nært match til Martin. Fartøjet mangler på listen i 1926. Vi ved ikke hvorfor.',
'A side building, first floor, 1930':'Et sidehus, første sal, 1930','The same four names':'De samme fire navne','The first line gives Martin’s occupation as fisherman. It also places him at the same address a year earlier. The children’s confirmations in 1934 and 1936 give Bjerggade 25 again. Sigrid’s own entry spells her middle name Elise.':'Første linje angiver Martins erhverv som fisker. Den placerer ham også på samme adresse året før. Børnenes konfirmationer i 1934 og 1936 angiver igen Bjerggade 25. Sigrids egen indførsel staver hendes mellemnavn Elise.',
'The four children from Løkken':'De fire børn fra Løkken','Niels Christian’s father, aunt and uncles   /   Jutland and Copenhagen':'Niels Christians far, faster og farbrødre   /   Jylland og København',
'The last columns of the 1901 census count four living children and three who had died. These are the four who grew up.':'De sidste kolonner i folketællingen 1901 tæller fire levende børn og tre afdøde. Det er de fire, der voksede op.',
'Christian, Ida and Axel were with their mother, Ane. Their older brother Hilbert had left the household. His baptism and his appearance at Christian’s wedding in 1915 connect him to the other three.':'Christian, Ida og Axel var hos deres mor Ane. Storebroderen Hilbert var flyttet hjemmefra. Hans dåb og deltagelse som vidne ved Christians vielse i 1915 forbinder ham med de tre andre.',
'The day they became Daurehøj':'Dagen de blev Daurehøj','Mother’s side   /   Brunshuse and Helnæs':'Mors side   /   Brunshuse og Helnæs',
'A clerk went back to three birth entries, fourteen years apart, and wrote the same date beside each brother’s name.':'En skriver vendte tilbage til tre fødselsindførsler med fjorten års mellemrum og skrev samme dato ved hver brors navn.',
'All three were sons of the fisherman Peder Pedersen and Anne Marie Johansen. The added notes record certificates issued in the name Daurehøj. Each birth originally appeared under Pedersen.':'Alle tre var sønner af fiskeren Peder Pedersen og Anne Marie Johansen. Tilføjelserne registrerer attester udstedt i navnet Daurehøj. Hver fødsel stod oprindeligt under Pedersen.',
'A fourth name in another parish':'Et fjerde navn i et andet sogn','On Helnæs, Peder Christian’s daughter Petra was fifteen. In her birth entry the clerk crossed out Pedersen and wrote Daurehøj. Petra and Martin, Marryon’s grandfather, were first cousins.':'På Helnæs var Peder Christians datter Petra femten. I hendes fødselsindførsel overstregede skriveren Pedersen og skrev Daurehøj. Petra og Martin, Marryons bedstefar, var fætre og kusiner.',
'All the branches at a glance':'Alle grene på én gang','Our Danish family     /     The family tree':'Vores danske familie     /     stamtræet',
'Read from left to right. Each step leads to the parents.':'Læs fra venstre mod højre. Hvert trin fører til forældrene.','Select a name to open the corresponding family page.':'Vælg et navn for at åbne den tilhørende familieside.',
'Living people appear by role. The four grandparents’ death years are family recollections or estimates.':'Levende personer vises efter rolle. De fire bedsteforældres dødsår er familiens erindringer eller skøn.',
})
DA.update({
'Niels’s birth':'Niels’ fødsel','Yvonne’s birth':'Yvonnes fødsel','Their wedding':'Deres vielse','Harry’s photo':'Fotografiet af Harry',
'The 1801 census':'Folketællingen 1801','Ane’s birth':'Anes fødsel','Ane’s burial':'Anes begravelse','Niels at sea':'Niels til søs','The four children':'De fire børn',
'Ellen’s birth':'Ellens fødsel','The family in 1880':'Familien i 1880','Anders’s parents':'Anders’ forældre',
'The couple’s card':'Parrets kort','Georg’s baptism':'Georgs dåb','His father’s name':'Hans fars navn',
'The poet’s letter':'Digterens brev','The editors’ identification':'Udgivernes identifikation','Erich’s family':'Erichs familie','Elisabeth’s family':'Elisabeths familie',
'The Norwegian record':'Den norske indførsel','The Nyborg heirs':'Arvingerne i Nyborg','The manor':'Herregården','Frederik’s parents':'Frederiks forældre',
'Erik’s portrait':'Eriks portræt','Margrethe’s portrait':'Margrethes portræt','Family study':'Familiestudie','The name conflict':'Navnekonflikten',
'The 1730 estate':'Skiftet fra 1730','The 1736 wedding':'Vielsen fra 1736','Palle’s birth':'Palles fødsel','Back to Mathæa':'Tilbage til Mathæa',
'Family identification   /   1988':'Familieidentifikation   /   1988','Taxi operator  ·  Hørve Lillebil and Asnæs Bilen':'Vognmand  ·  Hørve Lillebil og Asnæs Bilen',
'Sønderby and Dreslette   /   1943–57':'Sønderby og Dreslette   /   1943–57','Your grandmother, remembered as Marion':'Din mormor, husket som Marion',
'Harry in his taxi':'Harry i sin taxa','Asnæs in 1992':'Asnæs i 1992','The two firms':'De to firmaer','Age clue':'Aldersspor',
'The photograph':'Fotografiet','The confirmation':'Konfirmationen','Her family':'Hendes familie','The taxi advert':'Taxaannoncen',
'Does the notice identify a spouse?':'Identificerer notitsen en ægtefælle?','Are Harry Jensen and Daurehøj in one notice?':'Står Harry Jensen og Daurehøj i samme notits?','Are the taxi and the Amager petrol station in one item?':'Står taxaen og Amager-tankstationen i samme indslag?',
'The parish entry':'Kirkebogsindførslen','Sønderby and Brunshuse':'Sønderby og Brunshuse','1919–1997   ·   Fisherman':'1919–1997   ·   fisker','1921–1996   ·   Born at Aa, now Å':'1921–1996   ·   født i Aa, nu Å','1894–1966   ·   Born Pedersen':'1894–1966   ·   født Pedersen','1897   ·   Daughter of Karen Jensen':'1897   ·   datter af Karen Jensen','1895–1966   ·   Forestry worker':'1895–1966   ·   skovarbejder','Born in 1893   ·   From Skuderløse':'Født i 1893   ·   fra Skuderløse',
'The 1957 photograph':'Fotografiet fra 1957','Marryon’s albums':'Marryons album','Sonja’s portrait':'Sonjas portræt','The shared grave':'Den fælles grav','The family aboard Viking in 1925':'Familien om bord på Viking i 1925',
'The 1916 note':'Noten fra 1916','Martin’s wedding':'Martins vielse','The ship’s name':'Skibets navn','Their home in 1930':'Deres hjem i 1930','The two parish entries':'De to kirkebogsindførsler','Christian’s family':'Christians familie','Sonja’s family':'Sonjas familie','Harry and Marryon':'Harry og Marryon',
'Græsted, 1853':'Græsted, 1853','Laurits at nine':'Laurits som niårig','The wedding':'Vielsen','Four children':'Fire børn',
'The 1898 wedding':'Vielsen i 1898','Names in 1916':'Navne i 1916','In 1921':'I 1921','The house':'Huset',
'The household in 1840':'Husstanden i 1840','Confirmation':'Konfirmation','Clerk’s estate':'Degnens skifte','His mother':'Hans mor',
'The family in print':'Familien på tryk','Jens’s burial':'Jens’ begravelse','Mette’s parents':'Mettes forældre','The painting':'Maleriet',
'The editor’s notes':'Udgiverens noter','The museum':'Museet','Read the letter':'Læs brevet','The marriage':'Vielsen','The family line':'Slægtslinjen','Anna’s letter':'Annas brev',
'The rescue':'Redningen','The claim':'Erstatningssagen','The ship in Aberdeen':'Skibet i Aberdeen','The baptism':'Dåben','The burial':'Begravelsen','The family tree':'Stamtræet',
'The blank line':'Den tomme linje','The index':'Registret','The journal':'Journalen','Georg’s birth':'Georgs fødsel','Yvonne’s family':'Yvonnes familie','Five pages apart':'Fem sider fra hinanden',
'Household   01    /    Image 6':'Husstand   01    /    billede 6','Household   45    /    Image 11':'Husstand   45    /    billede 11',
'The bride and a witness, wedding no. 45':'Bruden og et vidne, vielse nr. 45','The full wedding entry':'Hele vielsesindførslen','Her parents’ wedding':'Hendes forældres vielse','Caren’s baptism':'Carens dåb','The Grønbechs':'Grønbech-familien',
'Open the full sheet in the estate papers':'Åbn hele arket i skiftepapirerne','Burial, 30 December':'Begravelse, 30. december','The petition':'Anmodningen','The list from May':'Listen fra maj','The Torm family':'Torm-familien','The brass worker':'Messingarbejderen',
'The first page':'Første side','The continuation':'Fortsættelsen','The family tomb':'Familiegraven','1655 baptism':'Dåben i 1655','The 1712 sale':'Salget i 1712','Find the corner':'Find hjørnet','The lost house':'Det tabte hus','The rest of the street':'Resten af gaden','A household of 27':'En husstand på 27',
'Den røde lokalbog, page 240':'Den røde lokalbog, side 240','1990 advert':'Annonce fra 1990','The 1987 directory':'Telefonbogen fra 1987','Harry in his taxi with reflectors':'Harry i sin taxa med reflekser','Asnæsbilen, page 280':'Asnæsbilen, side 280','Both 1994 listings':'Begge opslag fra 1994',
'The address on the census cover':'Adressen på folketællingens forside','Georg, Ellen and Yvonne at no. 45 in 1940':'Georg, Ellen og Yvonne i nr. 45 i 1940','1965   /   No. 45 in the street directory':'1965   /   nr. 45 i vejviseren','2011   /   No. 55 in the municipal planning record':'2011   /   nr. 55 i kommunens plansag','1968 directory':'Telefonbogen 1968','1969 directory':'Telefonbogen 1969','Two dwellings':'To boliger','The 2012 proposal':'Forslaget fra 2012','The 1915 wedding':'Vielsen i 1915','Hilbert’s record':'Hilberts indførsel','The grandparents':'Bedsteforældrene',
'House 4, census no. 195':'Hus 4, folketælling nr. 195','The four people in the house':'De fire personer i huset','Anna’s birth in 1897':'Annas fødsel i 1897','1875 wedding':'Vielsen i 1875','Karen’s birth':'Karens fødsel','Her confirmation':'Hendes konfirmation','Anna’s confirmation in 1911':'Annas konfirmation i 1911','Marryon’s birth':'Marryons fødsel','Marryon’s family':'Marryons familie',
'Anton, no. 4 in the boys’ book':'Anton, nr. 4 i drengebogen','Caroline, no. 5 in the girls’ book':'Caroline, nr. 5 i pigebogen','Todesgade in 1877':'Todesgade i 1877','Bagergade in 1879':'Bagergade i 1879','The census cover':'Folketællingens forside','Thomas and Mathea with five children':'Thomas og Mathea med fem børn','Otto’s birth':'Ottos fødsel','His burial':'Hans begravelse','Julie in 1883':'Julie i 1883','The Olsson name':'Navnet Olsson',
'The brothers':'Brødrene','Martin’s baptism':'Martins dåb','Anna as a child':'Anna som barn','The ship':'Skibet','Hans Adolf’s birth':'Hans Adolfs fødsel','Alma’s birth':'Almas fødsel','Sonja’s birth':'Sonjas fødsel',
'Sønderby parish book':'Sønderby kirkebog','The register':'Registret','The group photograph':'Gruppefotografiet','Her school photo':'Hendes skolefoto','Her albums':'Hendes album','Date heading':'Datooverskriften','Her parents’ stone':'Hendes forældres gravsten',
'Sønderby   /   Births, girls   /   No. 2':'Sønderby   /   fødte piger   /   nr. 2','Dreslette   /   Confirmations, girls   /   No. 9':'Dreslette   /   konfirmerede piger   /   nr. 9',
'Ship’s cover':'Skibets forside','Names on board':'Navne om bord','1924 register':'Registeret 1924','1925 register':'Registeret 1925','1926 register':'Registeret 1926','His family tree':'Hans stamtræ','Their address':'Deres adresse','1930 census':'Folketællingen 1930','Christian in 1934':'Christian i 1934','Sigrid in 1936':'Sigrid i 1936','Sigrid’s baptism':'Sigrids dåb',
'Ane’s household':'Anes husstand','The earlier census':'Den tidligere folketælling','The first Ida':'Den første Ida','The second Ida':'Den anden Ida','Niels’s family tree':'Niels’ stamtræ','The news from Løkken':'Nyhederne fra Løkken',
'Marryon’s great-grandfather':'Marryons tipoldefar','Fisherman on Helnæs':'Fisker på Helnæs','Open the register':'Åbn registret','Petra’s name in 1900':'Petras navn i 1900','Petra’s wedding, 1919':'Petras vielse, 1919','A story from her son':'En beretning fra hendes søn','The fishing family':'Fiskerfamilien',
'Back to contents':'Tilbage til indhold',
'Holbæk Amts Venstreblad, pp. 10 and 16':'Holbæk Amts Venstreblad, s. 10 og 16','Holbæk Amts Venstreblad, p. 14':'Holbæk Amts Venstreblad, s. 14','Venstrebladet, p. 8':'Venstrebladet, s. 8',
'In 1915 he was a witness at Christian’s wedding. He served on Gentofte’s municipal council from 1921 to 1925. An archive portrait survives from his final year on the council.':'I 1915 var han vidne ved Christians vielse. Han sad i Gentofte Kommunalbestyrelse fra 1921 til 1925. Et arkivportræt er bevaret fra hans sidste år i kommunalbestyrelsen.',
'He moved from Løkken to Ringkøbing and later to Gentofte. In 1940 his household included a second upholsterer, his son Niels Christian, your grandfather.':'Han flyttede fra Løkken til Ringkøbing og senere til Gentofte. I 1940 omfattede husstanden endnu en tapetserer, hans søn Niels Christian, din bedstefar.',
'A Copenhagen register calls her Ida Grønbæk Nielsen and gives the occupation chokoladearbejderske. Her own card and her husband’s agree on the mezzanine at Oehlenschlægersgade 75.':'Et københavnsk register kalder hende Ida Grønbæk Nielsen og angiver erhvervet chokoladearbejderske. Hendes eget kort og hendes mands stemmer om mezzaninen i Oehlenschlægersgade 75.',
'The youngest brother followed Hilbert into baking. In 1922 he and Else Cathrine were recorded on Sankt Hans Gade in Nørrebro. The card gives the same birthday as his baptism.':'Den yngste bror fulgte Hilbert ind i bagerfaget. I 1922 blev han og Else Cathrine registreret i Sankt Hans Gade på Nørrebro. Kortet angiver samme fødselsdato som hans dåb.',
'Portrait':'Portræt','Family':'Familie','The shop':'Butikken','Her job':'Hendes arbejde','Home':'Hjem','Card':'Kort','Else':'Else',
})
DA.update({
'Gentofte Church · wedding no. 22, 1949':'Gentofte Kirke · vielse nr. 22, 1949',
'Løkken · Ane Katrine Andersen and three children, 1901':'Løkken · Ane Katrine Andersen og tre børn, 1901',
'Tjæreby · deaths of Agnes and Ellen, 1901':'Tjæreby · Agnes’ og Ellens død, 1901',
'Copenhagen · 1890 census, Todesgade 2':'København · folketællingen 1890, Todesgade 2',
'Stenstrup · burial on 29 January 1796':'Stenstrup · begravelse 29. januar 1796',
'Øyer, Norway · 1677 baptisms, p. 12':'Øyer, Norge · dåb 1677, s. 12',
'Ribe Cathedral · baptism no. 31, 1648':'Ribe Domkirke · dåb nr. 31, 1648',
'Tirstrup · wedding of Palle and Anna':'Tirstrup · Palles og Annas vielse',
'Harløse Overdrev · the Olsen family on 1 February 1901':'Harløse Overdrev · familien Olsen 1. februar 1901',
'Ørnegårdsvej · 1916 census, occupations':'Ørnegårdsvej · folketællingen 1916, erhverv',
'Gadstrup · three generations under one roof, 1834':'Gadstrup · tre generationer under samme tag, 1834',
'Orø · Mette Torm and Jens Henrichsen, November 1683':'Orø · Mette Torm og Jens Henrichsen, november 1683',
'Dreslette · the 1916 addition to a birth in 1867':'Dreslette · tilføjelsen fra 1916 til en fødsel i 1867',
'Sønderby · wedding no. 4, 1917':'Sønderby · vielse nr. 4, 1917',
})
DA_MONTHS={'January':'januar','February':'februar','March':'marts','April':'april','May':'maj','June':'juni','July':'juli','August':'august','September':'september','October':'oktober','November':'november','December':'december'}
DA_TERMS=[
('Our Danish family','Vores danske familie'),('Private family atlas','Privat familieatlas'),
('A private family history','En privat familiehistorie'),('Inside the atlas','Indhold'),
('Read from left to right','Læs fra venstre mod højre'),('Back to contents','Tilbage til indhold'),
('Whole tree','Hele stamtræet'),('Family tree','Stamtræ'),('family tree','stamtræ'),
('Great-grandparents','Tipoldeforældre'),('Grandparents','Bedsteforældre'),('Parents','Forældre'),('You','Dig'),
('great-grandparents','tipoldeforældre'),('grandparents','bedsteforældre'),('parents','forældre'),
('Mother’s side','Mors side'),('His father’s family','hans fars familie'),('His mother’s family','hans mors familie'),
('Her father’s parents','hendes fars forældre'),('Her mother’s parents','hendes mors forældre'),
('Your grandmother','Din mormor'),('Her parents','Hendes forældre'),('Her grandparents','Hendes bedsteforældre'),
('Born at','Født i'),('Born in','Født i'),('Probably born','Sandsynligvis født'),('Probably buried','Sandsynligvis begravet'),
('Born','Født'),('before','før'),('Norway','Norge'),('Estate','skifte'),('now','nu'),
('Copenhagen','København'),('Jutland','Jylland'),('Funen','Fyn'),
('Died before','Død før'),('Died in','Død i'),('Died','Død'),('Buried in','Begravet i'),('Buried','Begravet'),
('Baptised','Døbt'),('Married in','Gift i'),('Married','Gift'),('Recorded in','Registreret i'),('With Estate in','Med skifte i'),
('aged','alder'),('About','Omkring'),('around','omkring'),('early','tidligt i'),('Northern Germany','Nordtyskland'),
('Forest keeper','Skovfoged'),('Fisherman','Fisker'),('Forestry worker','Skovarbejder'),('Master baker','Bagermester'),
('Baker','Bager'),('Chocolate worker','Chokoladearbejder'),('Saddler and upholsterer','Sadelmager og tapetserer'),
('Taxi operator','Vognmand'),('Adoptive father','Adoptivfar'),('from the','fra'),('on the','på'),
('Starting point','Udgangspunkt'),('Contents','Indhold'),('Private','Privat'),('page','side'),('of','af'),
('Wedding','Vielse'),('wedding','vielse'),('parish','sogn'),('Church','Kirke'),('church','kirke'),
('census','folketælling'),('Births, girls','Fødte, piger'),('Confirmations, girls','Konfirmerede, piger'),
('birth','fødsel'),('Birth','Fødsel'),('baptism','dåb'),('Baptism','Dåb'),('burial','begravelse'),
('register','register'),('directory','telefonbog'),('advert','annonce'),('portrait','portræt'),('photograph','fotografi'),
('family','familie'),('mother','mor'),('father','far'),('daughter','datter'),('children','børn'),('child','barn'),('son','søn'),
('household','husstand'),('house','hus'),('home','hjem'),('street','gade'),('entry','indførsel'),('record','optegnelse'),
('Open','Åbn'),
('the','den'),('and','og'),('from','fra'),('in','i'),('of','af'),
]
def da(s):
    s=str(s)
    if s in DA:return DA[s]
    s=re.sub(r'\bWith Estate in\b','Med skifte i',s)
    for en,dn in sorted(DA.items(),key=lambda item:len(item[0]),reverse=True):
        if en in s:s=s.replace(en,dn)
    for en,dn in DA_MONTHS.items():s=re.sub(rf'\b{en}\b',dn,s)
    for en,dn in DA_TERMS:
        s=re.sub(r'(?<!\w)'+re.escape(en)+r'(?!\w)',dn,s,flags=re.I)
    s=re.sub(r'\b(\d{1,2})(?!\.) (januar|februar|marts|april|maj|juni|juli|august|september|oktober|november|december)\b',r'\1. \2',s)
    s=s.replace('mid-2000s','midt i 2000\'erne')
    s=re.sub(r'\b(\d{3})0s\b',r'\g<1>0-tallet',s)
    s=re.sub(r'\bDød (\d{3,4}), alder (\d+)\b',r'Død \1 som \2-årig',s)
    s=s.replace('c. ','ca. ').replace(' Jan ',' jan. ')
    return s
def colour(k):return colours.get(P.get(k,{}).get('side'),green)
def plain(s):return str(s).replace('–','-').replace('—','-').replace('‑','-').replace('−','-')
def tw(s,f,z):return pdfmetrics.stringWidth(plain(s),f,z)
def area(x,y,w,h,fill=None,bd=None,r=0,lw=1):
    if fill:c.setFillColor(HexColor(fill))
    if bd:c.setStrokeColor(HexColor(bd))
    c.setLineWidth(lw)
    if r:c.roundRect(x,H-y-h,w,h,r,fill=bool(fill),stroke=bool(bd))
    else:c.rect(x,H-y-h,w,h,fill=bool(fill),stroke=bool(bd))
def dot(x,y,r,fill,bd=None):
    if bd:c.setStrokeColor(HexColor(bd));c.setLineWidth(1)
    if fill:c.setFillColor(HexColor(fill))
    c.circle(x,H-y,r,fill=bool(fill),stroke=bool(bd))
def line(x,y,xx,yy,col=grey,w=1):
    c.setLineWidth(w);c.setStrokeColor(HexColor(col));c.line(x,H-y,xx,H-yy)
def path(pts,col=grey,w=1):
    c.setStrokeColor(HexColor(col));c.setLineWidth(w)
    p=c.beginPath();p.moveTo(pts[0][0],H-pts[0][1])
    for x,y in pts[1:]:p.lineTo(x,H-y)
    c.drawPath(p)
def txt(x,y,t,z=14,f='M',col=ink,w=None,align='left',floor=8):
    t=plain(da(t))
    if w and tw(t,f,z)>w:z=min(z,w*z/tw(t,f,z))
    assert z>=floor-0.01,(t,z,floor)
    a=tw(t,f,z)
    if align=='center':x-=a/2
    if align=='right':x-=a
    assert x>0 and x+a<W+1 and y-z>0 and y<H,(x,y,a,t)
    c.setFont(f,z);c.setFillColor(HexColor(col));c.drawString(x,H-y,t)
    return a
def wrap(t,f,z,w):
    t=da(t)
    out=[]
    for word in t.split():
        if out and tw(out[-1]+' '+word,f,z)<=w:out[-1]+=' '+word
        else:out.append(word)
    return out
def prose(x,y,t,w,z=14,lead=20,f='M',col=ink,limit=99):
    ll=wrap(t,f,z,w)
    assert len(ll)<=limit, (len(ll),t)
    for i,ln in enumerate(ll):txt(x,y+i*lead,ln,z,f,col,w)
    return y+len(ll)*lead
def cap(x,y,t,col=green,z=10.4,w=None,align='left'):
    return txt(x,y,da(t).upper(),z,'B',col,w,align)
def link(x,y,w,h,to):
    r=(x,H-y-h,x+w,H-y)
    if isinstance(to,int):c.linkRect('',f'page-{to}',r,relative=0,thickness=0)
    else:c.linkURL(to,r,relative=0,thickness=0)
def ref(x,y,t,target,w,col=green,z=12.4):
    a=txt(x,y,t,z,'B',col,w)
    line(x,y+3,x+a,y+3,col,.54)
    if isinstance(target,str) and not target.startswith('http'):target=S[target][1]
    if target:link(x,y-z-2,a,1.58*z,target)
    return a
def place(q,x,y,w,h,cover=False):
    a=S[q];im=ImageReader(str(root/'Records'/a[2]));iw,ih=im.getSize()
    scale=(max if cover else min)(w/iw,h/ih)
    ww,hh=iw*scale,ih*scale
    c.saveState()
    pp=c.beginPath();pp.rect(x,H-y-h,w,h);c.clipPath(pp,stroke=0)
    c.drawImage(im,x+(w-ww)*.5,H-y-h+(h-hh)*.5,ww,hh,mask='auto')
    c.restoreState()
    link(x,y,w,h,a[1])
def seal(x,y,r,col=green,back=paper):
    dot(x,y,r,back,col)
    for k in range(3):
        length=r*(.44,.55,.72)[k]
        y0=y+r*(.03,.30,.53)[k]
        for s in (-1,1):
            p=c.beginPath();p.moveTo(x,H-y0)
            p.curveTo(x+s*length*.8,H-y0+.02*r,x+s*length*.83,H-y0+length*.50,x+s*length,H-y0+length*.84)
            p.curveTo(x+s*length*.46,H-y0+length*.76,x+s*length*.19,H-y0+length*.58,x,H-y0)
            c.setStrokeColor(HexColor(col));c.setLineWidth(r*.045);c.drawPath(p)
    line(x,y+r*.75,x,y-r*.61,col,r*.05)
    p=c.beginPath();p.moveTo(x,H-y+r*.12);p.curveTo(x-.27*r,H-y+r*.38,x-.16*r,H-y+r*.55,x,H-y+r*.79);p.curveTo(x+.16*r,H-y+r*.55,x+.27*r,H-y+r*.38,x,H-y+r*.12);c.drawPath(p)
def begin(n,title,pagesize=None,bg=paper):
    global W,H
    W,H=pagesize or landscape(A3)
    c.setPageSize((W,H));c.setLineJoin(1);c.setLineCap(1)
    c.bookmarkPage(f'page-{n}');c.addOutlineEntry(da(title),f'page-{n}',level=0)
    area(0,0,W,H,bg)
def htop(n,title,side,sub,accent=green):
    begin(n,title)
    seal(58,38,12)
    cap(80,42,'Our Danish family     /     '+side,accent,10.5)
    cap(W-49,42,'Private family atlas     /     '+f'{n:02}  of  {wall}',muted,10.5,align='right')
    line(46,61,W-46,61)
    txt(46,112,title,47,'T',ink,800)
    txt(47,141,sub,15,'M',muted,W-95,floor=12)
    if n in (10,11) or n >= 16 and n not in (26,27):return
    cap(W-47,99,'Read from left to right',accent,10.2,align='right')
    txt(W-47,117,'Each step leads to the parents.',12.2,'M',muted,align='right')
def foot(n,back=1,nxt=wall,txt1='Contents',txt2='Whole tree'):
    y=H-52
    line(46,y,W-46,y)
    ref(46,y+24,txt1,back,170,green,11.4)
    ref(191,y+24,txt2,nxt,176,green,11.4)
    txt(W-48,y+24,'Open the interactive edition for the evidence behind each family link.',11.4,'M',muted,W-423,'right')
    c.showPage()
def badge(x,y,k,sz=3):
    mode=P.get(k,{}).get('tier')
    if mode=='speculative':dot(x,y,sz,paper,rust)
    elif mode=='moderate_signal':dot(x,y,sz,rust)
def key(x,y,scale=1):
    def item(off,t,colour,stroke=None):
        dot(x+off*scale,y-3.6*scale,3.3*scale,colour,stroke)
        txt(x+(off+10)*scale,y,t,11.2*scale,'M',muted)
    item(0,'Published or indirect link',rust)
    item(230,'Single source or disputed detail',paper,rust)
def displaydate(k):
    if k=='you':return 'Udgangspunkt'
    if k in ('father','mother'):return 'Privat'
    return da(P[k]['life'])
def destination(k):
    if k in ('you','father','mother'):return 2
    if k=='marion':return 28
    if k=='harry':return 10
    p=P[k]
    q=p.get('linkref') or p['refs'].split()[0]
    if k=='niels':q='R17'
    if k=='yvonne':q='G20'
    return S[q][1] or chap.get(k,2)
def splitname(s,w,size):
    words=s.split()
    if tw(s,'H',size)<=w:return [s],size
    if len(words)==1:return [s],min(size,w/tw(s,'H',1))
    splits=[(' '.join(words[:i]),' '.join(words[i:])) for i in range(1,len(words))]
    a,b=min(splits,key=lambda l:max(tw(l[0],'H',1),tw(l[1],'H',1)))
    return [a,b],min(size,w/max(tw(a,'H',1),tw(b,'H',1)))
def node(k,x,mid,ww,hh,focus=False,scale=1,poster=False):
    t=mid-hh/2
    col=colour(k)
    role=k in ('you','father','mother')
    bg=col if focus else (faint if role else '#FFFDF8')
    fg=white if focus else ink
    detail='#E1ECE6' if focus else muted
    area(x,t,ww,hh,bg,col if focus else '#CFD6C9',5*scale,.9*scale)
    if not focus and not role:area(x,t+hh*.24,2.1*scale,hh*.52,col)
    pad=10*scale
    nz=(16.6 if hh>59*scale else 14.8)*scale
    name=names[k]
    ll,z=splitname(name,ww-pad*2.35,nz)
    assert z>=10.3*scale,(k,z)
    if len(ll)>1:z=min(z,hh*.258)
    gap=1.03*z
    if len(ll)==1:y=mid-1.6*scale
    else:y=mid-gap*.67-.2*scale
    for ln in ll:
        txt(x+pad,y,ln,z,'H',fg,ww-pad*2)
        y+=gap
    life=displaydate(k)
    txt(x+pad,mid+(hh*.5-8.5*scale),life,min(11.9*scale,hh*.20),'M',detail,ww-pad*2.1,floor=7.6*scale)
    if not focus:badge(x+ww-7*scale,t+7*scale,k,2.95*scale)
    elif P.get(k,{}).get('tier'):dot(x+ww-8*scale,t+8*scale,3.1*scale,brass if P[k]['tier']!='speculative' else None,brass)
    if not poster and (focus or k not in chap):chap[k]=page
    link(x,t,ww,hh,(chap.get(k,2) if poster else destination(k)))
def drawtree(start,stop,x,top,width,height,shrink=1,poster=False):
    pos={};leaf=[];edges=[]
    def visit(k,d=0):
        pr=() if k in stop else parents.get(k,())
        if not pr:
            center=len(leaf);leaf.append(k)
        else:
            c0=[visit(a,d+1) for a in pr]
            center=(c0[0]+c0[-1])/2
            edges.append((k,pr))
        pos[k]=(d,center)
        return center
    visit(start)
    if poster:shrink=min(shrink,height/len(leaf)/53.5)
    size=1+max(v[0] for v in pos.values())
    gutter=23*shrink if size>=5 else 36*shrink
    if poster:gutter=28*shrink
    span=(width+gutter)/size
    box=span-gutter
    interval=height/len(leaf)
    bh=min(75*shrink,interval-6.7*shrink)
    assert bh>44*shrink,(start,bh,len(leaf))
    def xy(k):
        col,cy=pos[k]
        return x+col*span,top+(cy+.5)*interval
    for k,pr in edges:
        x0,y0=xy(k);x0+=box
        for a in pr:
            x1,y1=xy(a);b=(x0+x1)/2
            path([(x0,y0),(b,y0),(b,y1),(x1,y1)],'#92A89C',1.22*shrink)
    for k in pos:
        x1,y1=xy(k)
        node(k,x1,y1,box,bh,k==start or (poster and k in ('niels','yvonne','harry','marion')),shrink,poster)
        visited.add(k)
    for i in range(size):
        k=next(k for k in pos if pos[k][0]==i)
        n=P[k]['generation'] if k in P else int(k!='you')
        lab={0:'You',1:'Parents',2:'Grandparents',3:'Great-grandparents'}.get(n,str(n-2)+'× great-grandparents')
        cap(x+i*span,top-12*shrink,lab,muted,12 if poster else 9.7*shrink,box-1)
def chapter(n,heading,side,sub,k,stop,scan,e_title,body,links):
    global page
    page=n
    accent=colour(k)
    htop(n,heading,side,sub,accent)
    drawtree(k,set(stop),47,190,W-94,382 if n!=5 else 387,.92 if n in (3,5,13,14,15) else 1)
    key(51,597)
    if n==2:txt(W-48,597,'Living people appear by role. Death years for the four grandparents come from family memory.',11.5,'M',muted,635,'right')
    elif n in (14,15):txt(W-48,597,'The identification of Anna Torm’s parents rests on published family histories.',11.5,'M',muted,635,'right')
    else:txt(W-48,597,'A single parent on a line means the other connection remains open.',11.5,'M',muted,622,'right')
    area(46,618,W-92,154,'#EAF0E8',None,5)
    ar=ImageReader(str(root/'Records'/S[scan][2])).getSize()
    iw=min(444,max(234,ar[0]/ar[1]*105))
    area(59,631,iw,109,'#F9F8F2')
    place(scan,59,631,iw,109)
    txt(59,756,{'L01a':'Løkken · 1 February 1901, household 146'}.get(scan,S[scan][0]),10.9,'B',accent,iw,floor=8)
    start=84+iw
    txt(start,651,e_title,25,'H',ink,W-start-68)
    prose(start,675,body,W-start-67,13.4,17.4,'M',ink,4)
    left=start
    for label,q in links:
        left+=ref(left,751,label,q,min(235,W-left-62),accent,11.5)+22
    foot(n)

# A reader can turn the pages or jump straight to a family.
page=1
begin(1,'Our Danish family')
area(0,0,W*.583,H,dark)
seal(81,78,27,brass,dark)
cap(127,83,'A private family history    /    December 2026',lime,11.4)
txt(57,207,'Niels & Yvonne',75,'T',paper,576)
txt(57,284,'Harry & Marryon',76,'I',brass,591)
line(60,326,628,326,'#668579',.84)
prose(60,374,'A bicycle behind a butcher’s shop. A telephone number painted on a taxi door. Four names remembered by their grandchild.',543,24.5,31,'T',paper,4)
prose(60,500,'Their families lead us to a boy aboard a sailing ship in Sønderborg, the fishing boats of Løkken, a rectory on Strynø and two sisters in a Norwegian estate.',535,16.3,24,'M',lime,4)
place('G49',60,605,571,108)
cap(60,739,'Gentofte Church    /    14 May 1949    /    Wedding no. 22',brass,10.6)
txt(60,787,'The witnesses were the fathers of the bride and groom.',14.8,'M',paper,572)
start=W*.583+44
cap(start,79,'Inside the atlas',green,12.4)
line(start,105,W-45,105)
contents=[('The four grandparents',2),('The Grønbechs of Løkken',3),('Birthe and the family in Nejede',4),('Yvonne’s parents and grandparents',5),('The island priest on Strynø',6),('A family on both sides of the sea',7),('The bishop and his wife',8),('The sisters in the estate papers',9),('Harry, Marryon and the taxi firms',10),('Marryon’s family on Funen',11),('From Gilleleje to Harløse',12),('The railway crossing at Gentofte',13),('The two Bodils in Gadstrup',14),('The Torm and Worm families',15),('The family in the 1647 painting',16),('Two notices from Løkken',17),('From Christensen to Olsson',18),('Five pages apart in Løkken',19),('Anna’s letter and her sons',20),('The brass worker in Klareboderne',21),('Harry’s two taxi companies',22),('One house on Brogårdsvej',23),('Anna’s childhood on Funen',24),('Caroline’s family in two towns',25),('Christian Richard’s fishing family',26),('Sonja’s parents and grandparents',27),('Marryon in two parish books',28),('From Viking to Bjerggade',29),('The four children from Løkken',30),('The day they became Daurehøj',31),('Harrys navn og huset på Skolegade',32),('All the branches at a glance',wall)]
for i,(label,num) in enumerate(contents):
    y=121+i*16.45
    txt(start,y,f'{num:02}',13,'B',rust)
    txt(start+41,y,label,16.3,'T',ink,W-start-94)
    line(start,y+5.4,W-45,y+5.4)
    link(start,y-14,W-start-45,16.45,num)
txt(start,663,'How to read this book',21,'H',green)
prose(start,691,'Select a chapter above. On the family pages, select a name or scan to open the evidence. The large chart on the last page links back to these pages. A filled brown dot flags a qualified link. An open circle marks a disputed detail or a single source.',W-start-54,13.2,18.3,'M',muted,6)
c.showPage()
chapter(2,'The four grandparents','The starting point',
        'A 1949 wedding names the parents of Niels and Yvonne. In the 1943 birth register, Marryon’s entry names Christian Richard and Sonja.',
        'you',['christian','birthe','georg','ellen','christianD','sonjaC'],'G49',
        'Both fathers stood as witnesses',
        'The bride’s name was Yvonne Feuer Olsson. She was born in Gentofte on 3 August 1920. Niels Christian Grønbech was born in Ringkøbing on 10 June 1917. They married in Gentofte Church on 14 May 1949. You remember them both at Mariebjerg Kirkegård.',
        [('Niels’s birth','R17'),('Yvonne’s birth','G20'),('Their wedding','G49'),('Harry’s photo','P88')])
chapter(3,'The Grønbechs of Løkken','Niels   /   His father’s family',
        'This line runs from an upholsterer in Gentofte back to a joiner living on the North Sea coast.',
        'christian',[],'L01a','Three birthdays identify their mother',
        'The 1901 census lists Christian, Ida and Axel with their mother, Ane Katrine Andersen. In their birth records she is Guldbek. All three birthdays agree. The record of Ane’s death repeats her husband’s full name and points back to her own baptism in Hjørring.',
        [('The 1801 census',19),('Ane’s birth','HJ54'),('Ane’s burial','L29a'),('Niels at sea',17),('The four children',30)])
chapter(4,'Birthe and the family in Nejede','Niels   /   His mother’s family',
        'Birthe was born in Hillerød. Her father was then a stable master. The family later farmed at Harløse Overdrev.',
        'birthe',['laurits'],'TJ01','Two entries beside each other',
        'Birthe was seven when her baby sister Agnes died in July 1901. Their mother Ellen died in September. The register gives Ellen’s birthplace and parents in Nejede. Her father’s own death entry leads back another generation to Lars Olsen and Maren Pedersdatter in Græse.',
        [('Ellen’s birth','A70'),('The family in 1880','A80'),('Anders’s parents','A94')])
chapter(5,'Yvonne’s parents and grandparents','Yvonne   /   Copenhagen and Jutland',
        'Her father Georg was an authorised weigher and measurer. Her mother Ellen was born in Roskilde.',
        'yvonne',['georgine','hans','inger'],'CT90','The fourth floor at Todesgade 2',
        'In 1880 Caroline was four and living with four siblings at Bagergade 3B in Copenhagen. By 1890 she lived at Todesgade 2. She gave birth to Georg there in 1893. Thomas Mikkelsen, a shoemaker from the same street, was a baptismal witness.',
        [('The couple’s card','FO96'),('Georg’s baptism','C93'),('His father’s name',18),('Georgina',6)])
chapter(6,'The island priest on Strynø','Yvonne   /   The Bendixen and Fog families',
        'Follow Yvonne through Georg, Caroline and Mathea to Georgina Bendixen. She was born on Strynø in June 1814.',
        'georgine',['erich','saabye'],'ST96','“My beloved mother”',
        'In 1796 a son recorded the burial of Maren Bjørn Allerup. He wrote that she had lived to see 99 descendants across three generations. One was her grandson Rasmus. In a letter from 1804, the poet Adam Oehlenschläger described this island priest as a decent, very courteous man.',
        [('The poet’s letter','Oe1'),('The editors’ identification','Oe4'),('Erich’s family',7),('Elisabeth’s family',9)])
chapter(7,'A family on both sides of the sea','Yvonne   /   The Monrad, Cold and Grønnevald families',
        'Erich was Mathæa’s father. His father was baptised in Norway and his mother in Nyborg on Funen.',
        'erich',['frederikm'],'NO77','A child in Norway, a minister in Denmark',
        'The Øyer church book names the boy Hans and his father Frederik in 1677. Hans later served the Danish parish of Hesselager. In 1717 a probate in Nyborg listed Birgitte, his wife, among the grandchildren of Margrethe Foss. Her father Poul once owned Hesselagergård.',
        [('The Norwegian record','NO77'),('The Nyborg heirs','NG17'),('The manor','HG'),('Frederik’s parents',8)])
chapter(8,'The bishop and his wife','Yvonne   /   The families of Erik and Margrethe',
        'Frederik’s baptism is in Ribe. Later generations lived in Norway. Earlier parentage here relies on published studies.',
        'frederikm',[],'RI48','Two portraits you can still see',
        'The baptism names the father as Bishop Dr Erich Monrad. A study of the family names the mother as Margrethe Bang. Photographs survive of both portraits in Den Gamle By. The early Monrad parentage and the surname of Margrethe’s mother require particular care.',
        [('Erik’s portrait','PAINT'),('Margrethe’s portrait','PAINT2'),('Family study','PT74'),('The name conflict','WA65')])
chapter(9,'The sisters in the estate papers','Yvonne   /   The Saabye and Storch families',
        'Elisabeth was Mathæa’s mother. A wedding in Denmark identifies a woman named in an estate in Norway.',
        'saabye',[],'TS36','A sister-in-law in the church book',
        'A Norwegian estate lists Anne Mallene beside a sister married to Steen Winther. Six years later, Steen recorded Palle’s wedding in Tirstrup. The bride, Anna Magdalene, was his late wife’s sister. Those relationships help distinguish her from an aunt with the same name.',
        [('The 1730 estate','LS30'),('The 1736 wedding','TS36'),('Palle’s birth','TS06'),('Back to Mathæa',6)])
page=10
htop(10,'Harry, Marryon and the taxi firms','Mother’s side   /   Odsherred and Funen',
    'Your memory of Hørve Lillebil led to Harry’s photograph. Your memory of a second company helped test that identification.',rust)
x0=46;gap=26;w=(W-92-gap)/2;xx=x0+w+gap
area(x0,176,w,391,'#E6EDE6',None,5)
area(xx,176,w,391,'#F1E9DA',None,5)
for x,head,name,what,col in [(x0,'Family identification   /   1988','Harry Jensen','Taxi operator  ·  Hørve Lillebil and Asnæs Bilen',green),(xx,'Sønderby and Dreslette   /   1943–57','Marryon Daurehøj','Your grandmother, remembered as Marion',rust)]:
    cap(x+24,210,head,col,11)
    txt(x+24,256,name,34,'T',ink,w-47)
    txt(x+24,282,what,14.4,'B',col,w-47)
    line(x+24,300,x+w-24,300,'#C7CEBD')
prose(x0+24,333,'Du genkendte din morfar på et arkivfoto. På billedet fra 1988 ses nummeret til Hørve Lillebil på døren. I 1994 står Harry Jensen ved begge firmaer.',w-51,15,20.5,'M',ink,4)
place('T94a',x0+25,397,w-53,25)
place('T94h',x0+25,426,w-53,23)
prose(x0+24,473,'To billedtekster fra festen i 1993 siger Madsen, mens årets telefonbog siger Jensen. På et skøde fra 1980 står navnet Harry Frode Jensen. På side 32 kan du se, hvad der knytter navnet til din morfar.',w-51,13.2,17,'M',ink,3)
ref(x0+24,542,'Harry in his taxi','P88',155,green,13)
ref(x0+164,542,'Asnæs i 1993','T93a',126,green,13)
ref(x0+293,542,'De to skøder',32,117,green,13)
ref(x0+417,542,'Age clue','H93wed',106,green,13)
prose(xx+24,333,'The archive calls girl no. 19 in a 1957 photograph Marion Dauerhøj. Look for the third girl seated from the right. You confirmed that the Marryon in the parish books was your grandmother Marion.',w-51,15,20.5,'M',ink,5)
prose(xx+24,448,'Den 4. februar 1980 optræder Marryon Jensen tæt på Højbjergvej 4 og ordet »død« i avisregistret. Adressen passer med Harrys på skødet fra august. Marryon kan allerede have været død, da han købte huset i Hørve.',w-51,15,20.5,'M',ink,5)
ref(xx+24,542,'The photograph','https://arkiv.dk/vis/798252',150,rust,13)
ref(xx+177,542,'The confirmation','https://arkivalieronline.rigsarkivet.dk/da/billedviser?bsid=0178987#178987,30359257',160,rust,13)
ref(xx+343,542,'Her family',11,160,rust,13)
txt(47,622,'Three newspaper issues worth reading',28,'H',ink)
txt(47,648,'Holbæk Stadsarkiv lists all three issues. These dates belong to the newspapers. The articles still need to be read.',14.1,'M',muted)
for i,(date,part,t,to) in enumerate([('4 February 1980','Holbæk Amts Venstreblad, pp. 10 and 16','Er det Marryons dødsomtale?','M80HD'),('16 February 1991','Holbæk Amts Venstreblad, p. 14','Are Harry Jensen and Daurehøj in one notice?','H91n'),('1 May 1995','Venstrebladet, p. 8','Are the taxi and the Amager petrol station in one item?','H95pet')]):
    x=47+i*(W-74)/3
    line(x,675,x+333,675)
    ref(x,702,date,to,312,rust,15.2)
    txt(x,725,part,13.7,'M',ink)
    txt(x,748,t,13,'M',muted,333)
foot(10,1,22,'Contents','The taxi advert')
chap['harry']=10
chap['marion']=28
page=11
htop(11,'Marryon’s family on Funen','Mother’s side   /   Sønderby and Dreslette',
     'Two generations were born in Å. Sonja Christiansen arrived there in 1921 and her daughter Marryon followed in 1943.',rust)
area(46,173,W-92,76,'#F1E9DA',None,5)
cap(66,201,'17 March 1943    /    Sønderby parish',rust)
txt(66,229,'Marryon’s parents married in Assens three months later, on Sonja’s 22nd birthday.',23,'H',ink,W-327)
ref(W-202,219,'The parish entry','SB43',144,rust,12.9)
cap(48,283,'Your grandmother',rust,10.6)
cap(368,283,'Her parents',rust,10.6)
cap(777,283,'Her grandparents',rust,10.6)
def relative_card(x,mid,w,a,b,q,focus=False):
    area(x,mid-29,w,58,rust if focus else white,grey,5)
    txt(x+13,mid-3,a,18.3,'H',paper if focus else ink,w-26)
    txt(x+13,mid+16,b,11.9,'M',paper if focus else muted,w-26)
    link(x,mid-29,w,58,S[q][1])
for x0,x1,y0,y1 in [(299,368,440,368),(299,368,440,512),(698,777,368,332),(698,777,368,404),(698,777,512,476),(698,777,512,548)]:
    xm=(x0+x1)/2
    path([(x0,y0),(xm,y0),(xm,y1),(x1,y1)],'#BAA68B',1.45)
relative_card(47,440,252,'Marryon Daurehøj','Sønderby and Brunshuse','DR57',True)
relative_card(368,368,330,'Christian Richard Daurehøj','1919–1997   ·   Fisherman','DR19c')
relative_card(368,512,330,'Sonja Christiansen','1921–1996   ·   Born at Aa, now Å','SB21')
relative_card(777,332,W-823,'Martin Daurehøj','1894–1966   ·   Born Pedersen','DR19w')
relative_card(777,404,W-823,'Anna Jensen','1897   ·   Daughter of Karen Jensen','DR97')
relative_card(777,476,W-823,'Hans Adolf Christiansen','1895–1966   ·   Forestry worker','SB66')
relative_card(777,548,W-823,'Alma Augusta Rasmussen','Born in 1893   ·   From Skuderløse','SB17')
ref(49,545,'The 1957 photograph','DRp',201,rust,12.6)
ref(49,568,'Marryon’s albums','DRbooks',215,rust,12.6)
ref(370,568,'Sonja’s portrait','SG53',141,rust,12.6)
ref(505,568,'The shared grave','DRstone',150,rust,12.6)
area(46,602,W-92,171,'#EAF0E8',None,5)
place('VK25',61,617,381,107)
txt(64,751,'The family aboard Viking in 1925',12.4,'B',green,375)
txt(464,638,'From Pedersen to Daurehøj',27,'H',ink)
prose(464,664,'The name Daurehøj appears in a note added to the 1867 birth of Martin’s father, Johan Frederik Pedersen. It records a certificate issued on 15 June 1916. In 1925 the census found Martin, Anna, Christian Richard and his sister Sigrid aboard a sailing vessel in Sønderborg.',W-538,13.4,17.4,'M',ink,4)
ref(464,752,'The 1916 note','DR67',152,green,12.3)
ref(616,752,'Martin’s wedding','DR19w',166,green,12.3)
ref(796,752,'The ship’s name','VKc',160,green,12.3)
ref(965,752,'Their home in 1930',29,160,green,12.3)
ref(49,590,'The two parish entries',28,215,rust,12.6)
ref(370,590,'Christian’s family',26,134,rust,12.6)
ref(520,590,'Sonja’s family',27,169,rust,12.6)
foot(11,10,1,'Harry and Marryon','Contents')
chapter(12,'From Gilleleje to Harløse','Niels   /   Birthe’s father',
        'Laurits and Ellen were married at Hillerød on 8 November 1890, the day before he turned thirty.',
        'laurits',[],'TJ1f','The four children in house no. 70',
        'In February 1901 Anders Olaf, Birthe Johanne, Axel Villiam and Agnes Marie were together at Harløse Overdrev. Their father Laurits farmed the land. Thirty-one years earlier he was one of four boys in a day labourer’s household on the coast at Gilleleje.',
        [('Græsted, 1853','GR53w'),('Laurits at nine','GL70'),('The wedding','H90'),('Four children','TJ1f')])
chapter(13,'The railway crossing at Gentofte','Yvonne   /   Ellen’s family',
        'The 1916 census gives both Hans Kristian and Inger work at the railway crossing on Ørnegårdsvej.',
        'ellen',['larsA','hedvig','jacobC','aneC'],'HC16w','A job for both grandparents',
        'Inger was the daughter of a weaver. Her husband was the son of a forest keeper. In Gentofte, the couple worked at the crossing. Inger also witnessed Yvonne’s baptism. A later photograph shows the crossing keeper’s house after it had been enlarged.',
        [('The 1898 wedding','RF98'),('Names in 1916','HC16'),('In 1921','HC21'),('The house','GW45')])
chapter(14,'The two Bodils in Gadstrup','Yvonne   /   A weaver and a shoemaker',
        'Inger’s mother Bodil Larsdatter shared a first name with her grandmother, Bodil Jørgensdatter.',
        'bodilL',['annaT','wilhelmM'],'GA34','Three generations in one house',
        'The 1834 census names the widow Bodil as the mother of the woman of the house. That woman, Hedvig Kirstine, appears as Andreasdatter here and as Meier in 1840. Her confirmation and marriage records both give the date of her vaccination as 22 November 1816.',
        [('The household in 1840','GA40'),('Confirmation','GA23'),('Wedding','GA33'),('Clerk’s estate','ME94'),('His mother',20)])
chapter(15,'The Torm and Worm families','Yvonne   /   A proposed descent',
        'An estate names Christian as Anna’s son. A family history identifies her parents. We are still looking for a record that names them.',
        'annaT',[],'OR83','A wedding at home on Orø',
        'A parish register records the marriage of Jens Henriksen and Mette Torm by royal permission on 27 November 1683. The entry names the couple. The identification of Anna as their daughter comes from published accounts. In the 1647 painting, look for Mette’s parents, Erik Torm and Søster Worm.',
        [('The family in print','GI48'),('Jens’s burial','VR13'),('Mette’s parents','PT62'),('The painting',16)])
page=16
htop(16,'The family in the 1647 painting','Yvonne   /   The proposed Worm connection',
    'Ole Worm’s daughter Søster and her husband Erik Torm appear in this family group. The route back to them depends on page 15.')
area(46,171,769,435,'#E4DFD0',None,4)
place('OW47',53,178,755,421)
cap(845,191,'Reading the portrait',green,11.2)
prose(845,230,'Start at the left of the back row.',W-896,21,24,'H',ink,2)
prose(845,295,'The third figure is Thomas Fincke, a mathematician. The fifth is his son-in-law, the physician and collector Ole Worm. These identifications come from the editor of Ole’s letters.',W-899,14.4,20,'M',ink,7)
prose(845,442,'The artist included people who had already died. Ole’s first wife Dorthe, the mother of Søster, died in 1628. Their granddaughter Mette was born eight years after the painting.',W-899,14.4,20,'M',ink,7)
ref(845,586,'The editor’s notes','OWKEY',143,green,12.5)
ref(1001,586,'The museum','OW47',130,green,12.5)
txt(48,628,'Photo © Lennart Larsen, Nationalmuseet   ·   DMR-167916   ·   Unchanged',11.9,'M',muted,435)
ref(493,628,'CC BY-SA 4.0','https://creativecommons.org/licenses/by-sa/4.0/',142,green,11.9)
area(46,651,W-92,122,'#EAF0E8',None,5)
cap(64,677,'18 April 1640     /     Ole Worm to Thomas Bartholin',green,10.5)
txt(64,717,'“Min Datter Søster har jeg lovet til vor Kollega Magister Erik Torm.”',26,'I',ink,W-310)
txt(64,747,'Ole tells his correspondent that he has promised his daughter Søster to their colleague Erik Torm. They married in June.',13.1,'M',muted,W-310)
ref(W-201,706,'Read the letter','OW40',136,green,12.6)
ref(W-201,738,'The marriage','ETDB',136,green,12.6)
foot(16,15,20,'The family line','Anna’s letter')

page=17
htop(17,'Two notices from Løkken','Niels   /   His grandfather at sea',
    'The first notice carries the name of Niels Senius Grønbech at the foot of the column. In the second, look for his full name near the top.')
area(46,170,634,431,'#E8E3D7',None,4)
place('L88f',59,182,334,407)
line(405,184,405,586,'#CEC5B4')
place('L93a',424,182,235,407)
cap(47,623,'Left    /    Berlingske Tidende',green,10)
cap(378,623,'Right    /    Vendsyssel Tidende',green,10)
ref(47,647,'21 January 1888, page 3','L88f',292,green,12.7)
ref(378,647,'29 November 1893, page 2','L93a',286,green,12.7)
x=711
cap(x,188,'9 July 1887    /    A crew of four',rust,11.3)
txt(x,225,'Seven hours back to land',27,'T',ink,W-x-53)
prose(x,253,'The fishermen were tending lobster pots when the steamer Faithlie struck their boat. All four ended up in the water. According to a report published ten days later, the fishing boats that brought them ashore took seven hours to get there.',W-x-51,14.4,19.5,'M',ink,5)
prose(x,363,'In January the men thanked those who helped them win £100 in compensation. The name on the bottom left is that of your great-great-grandfather.',W-x-51,14.4,19.5,'M',ink,4)
ref(x,433,'The rescue','L87p',119,green,12.5)
ref(x+122,433,'The claim','L88h',127,green,12.5)
ref(x+240,433,'The ship in Aberdeen','Lsh',182,green,12.5)
line(x,454,W-49,454)
cap(x,482,'6 November 1893    /    A second boat',rust,11.3)
txt(x,517,'The appeal for Ane',27,'T',ink,W-x-53)
prose(x,547,'Niels fell overboard from the Karoline Marie. He was 33. Two days later, neighbours asked for help for Ane, who had four young children. Her son Christian was six. The appeal said she was expecting another baby.',W-x-51,14.4,19.5,'M',ink,5)
area(46,671,W-92,101,'#EAF0E8',None,5)
cap(64,699,'26 November 1893    /    Twenty days later',green,10.6)
txt(64,735,'The baby was named Nielsine Vilhelmine.',24,'I',ink,564)
txt(64,757,'Both Ane and Niels’s mother were witnesses. Nielsine died at five in June 1899.',13.1,'M',muted,645)
ref(778,710,'The baptism','L93n',158,green,13.2)
ref(960,710,'The burial','L99n',146,green,13.2)
ref(778,746,'The four children',30,154,green,13.2)
ref(960,746,'The family tree',3,163,green,13.2)
foot(17)

page=18
htop(18,'From Christensen to Olsson','Yvonne    /    Her grandfather in Copenhagen',
     'The military clerk crossed out one name and wrote another. In the Ministry of Justice register we learn why.',colour('yvonne'))
area(46,169,610,234,'#E6E4D9',None,4)
place('FO91',55,178,592,216)
ref(48,426,'Copenhagen, military roll P, entry 1720','FO91',455,green,12.5)
area(685,169,W-731,555,'#E6E4D9',None,4)
place('FO93a',696,180,W-753,533)
ref(685,749,'Ministry of Justice, entry 2589 on folio 553','FO93a',440,green,12.5)
line(46,444,654,444)
cap(48,471,'10 October 1873    /    Døjringe',rust,11.3)
txt(48,504,'One boy, two books',25,'T',ink,595)
prose(48,530,'One parish register leaves the name blank. The other gives Julius Christensen. At fourteen he was baptised in Copenhagen, where the military index lists him as Frederik Julius Christensen. In the roll above, the clerk wrote Olsson under the crossed-out name.',602,14.4,19,'M',ink,4)
cap(48,617,'14 November 1893    /    Copenhagen',rust,11.3)
txt(48,648,'His stepfather’s request',25,'T',ink,595)
prose(48,674,'After his mother died, her husband, shoemaker Per Olsson, applied to adopt her son. Look near the foot of the grant for his new name, Frederik Julius Olsson. Nineteen days later his son Georg was born. Georg would pass that name on to Yvonne.',602,14.4,19,'M',ink,4)
x=48
for label,q in [('The blank line','FO73'),('Julius Christensen','FO73m'),('The index','FO91i'),('The journal','FO93j'),('Georg’s birth','C93')]:
    x+=ref(x,764,label,q,158,green,12.1)+20
foot(18,5,19,'Yvonne’s family','Five pages apart')

page=19
htop(19,'Five pages apart in Løkken','Niels   /   Two children in the census',
     'On 1 February 1801, a census taker wrote down the names of two children who would marry twenty years later.')
col=(W-119)/2
for left,code,number,person,story in [
    (46,'LC01','01    /    Image 6','Niels Andreas, aged six','His father Michel was a joiner without land. His mother was Johanne Marie Christensdatter. Beside Niels Andreas the clerk wrote deres søn, their son. The three of them open the list for Løkken.'),
    (73+col,'KI01','45    /    Image 11','Caren, still a baby','Her father worked on a coastal trading boat. Her mother was Johanne Cathrine Michelsdatter. The priest had baptised Caren in November. The 1 beside her name means she was in her first year.')]:
    cap(left,177,'Household   '+number,rust,11)
    area(left,193,col,151,'#E6E4D9',None,4)
    place(code,left+6,200,col-12,137)
    txt(left,380,person,24.5,'T',ink,col)
    prose(left,406,story,col-13,14.4,19.5,'M',ink,4)
line(46,492,W-46,492)
cap(46,523,'28 December 1821    /    Furreby church',green,11.3)
txt(46,558,'A surname split across two lines',26,'T',ink,625)
area(46,581,640,136,'#E6E4D9',None,4)
place('KI21',54,589,624,120)
ref(46,746,'The bride and a witness, wedding no. 45','KI21',354,green,12.7)
ref(411,746,'The full wedding entry','L21',217,green,12.7)
txt(720,552,'Ing  /  strup',24,'T',rust,410)
prose(720,582,'Follow the bride’s name from the end of one line to the beginning of the next. She is Karen Christensdatter Ingstrup. A witness on the right is Chr. Chr. Ingstrup.',W-775,14.4,19.5,'M',ink,4)
prose(720,671,'Her father used the name at his wedding in 1799. In June 1822, Karen and Niels had a son. They called him Michael. He became a skipper.',W-775,14.4,19.5,'M',ink,4)
ref(720,763,'Her parents’ wedding','KI99',167,green,12.7)
ref(925,763,'Caren’s baptism','KI00',160,green,12.7)
foot(19,3,wall,'The Grønbechs','Whole tree')

page=20
htop(20,'Anna’s letter and her sons','Yvonne   /   Copenhagen, 1735–1772',
    'A folded letter survives among the papers of Anna Dorthea Torm. It helps explain what her sons asked of the court.')
cap(46,180,'28 September 1769   /   The letter',rust,11)
area(46,196,461,550,'#E6E4D9',None,4)
place('TM69',54,204,445,534)
ref(46,769,'Open the full sheet in the estate papers','TM69',409,green,12.4)
cap(538,180,'24 December 1771   /   The list of heirs',green,11)
area(538,196,339,228,'#E6E4D9',None,4)
place('TM71',543,201,329,218)
txt(899,222,'One mother,',22,'T',ink,231)
txt(899,248,'four sons',22,'T',ink,231)
prose(899,278,'Look near the foot of the page. The clerk wrote Christian Friderich, then his occupation and parish on the next line. He was the parish clerk of Gadstrup.',W-952,13.4,18,'M',ink,8)
ref(899,417,'Burial, 30 December','TM71b',221,green,12.5)
line(538,445,W-46,445)
cap(538,475,'2 March 1772   /   Two signatures',green,11)
txt(538,510,'What to do with her clothes',25,'T',ink,373)
prose(538,536,'Christian and his brother Erich Wilhelm asked the court to keep their mother’s clothes out of the auction. They referred to her own wishes in the letter on the left. A list from May records the division and names two granddaughters.',359,13.5,18.3,'M',ink,6)
ref(538,656,'The petition','TM72m',124,green,12.4)
ref(682,656,'The list from May','TM72d',174,green,12.4)
area(911,470,233,174,'#E6E4D9',None,4)
place('TM72b',916,475,223,164)
area(538,682,W-584,90,'#EAF0E8',None,5)
cap(554,704,'The name in the royal records',green,10.5)
prose(554,726,'An index calls her Anna Dorothea Torm, widow of Frederik Meyer. A later book calls him Wilhelm. Turn the page for a clue about her parents.',366,12.2,15.2,'M',ink,3)
place('TM35i',935,695,195,63)
foot(20,15,21,'The Torm family','The brass worker')

page=21
htop(21,'The brass worker in Klareboderne','Yvonne   /   Copenhagen, 1712–1728',
    'Where did Mette Torm spend her last days? A few words at the top of a page may connect her to Anna’s family.')
cap(46,179,'9 April 1723    /    The last line and the page that follows',green,11)
area(46,195,565,258,'#E6E4D9',None,4)
place('TM23',53,201,551,70)
place('TM23b',53,279,551,167)
ref(46,478,'The first page','TM23',141,green,12.5)
ref(184,478,'The continuation','TM23b',154,green,12.5)
ref(337,478,'The family tomb','TM23t',136,green,12.5)
ref(478,478,'1655 baptism','TM55b',128,green,12.5)
txt(645,215,'Mette’s husband and father',24,'T',ink,485)
prose(645,245,'At the bottom of the first page Mette is identified as the widow of Jens Henrichsen. The next page names her father, Erich Torm. She was laid to rest in his tomb in Vor Frue, the church where he had served as a priest.',W-703,14.4,19.5,'M',ink,5)
txt(645,354,'Whose home?',24,'T',rust,474)
prose(645,383,'The address seems to say “from the brass worker’s home in Klareboderne”. In 1712 a brass worker named Frederik Meyer had bought the property at the corner of Pilestræde. He still owned it in 1728.',W-704,14.4,19.5,'M',ink,5)
ref(645,478,'The 1712 sale','TM12',130,green,12.5)
ref(791,478,'Find the corner','TM1k',142,green,12.5)
line(46,503,W-46,503,grey)
cap(46,533,'The fire of 1728    /    Two lists',rust,11)
area(46,550,428,149,'#E6E4D9',None,4)
place('TM28',53,556,414,137)
ref(46,723,'The lost house','TM28',144,green,12.4)
ref(206,723,'The rest of the street','TM28c',210,green,12.4)
area(496,549,304,175,'#E6E4D9',None,4)
place('TM28o',502,554,292,165)
ref(498,750,'A household of 27','TM28o',225,green,12.4)
txt(824,546,'A clue to Anna',23,'T',ink,W-876)
prose(824,575,'After the fire Friderich Meyer lodged with a publican. The clerk counted a wife, two children and a male helper. No one else in his family is named.',W-873,13.2,17.4,'M',ink,6)
prose(824,678,'The trade and street support the family histories. Neither list calls Anna the daughter of Mette and Jens. They remain possible ancestors.',W-873,13.2,17.4,'M',ink,5)
foot(21,20,16,'Anna’s letter','The painting')

page=22
htop(22,'Harry’s two taxi companies','Harry   /   Odsherred, 1985–1995',
    'You remembered Hørve Lillebil before you saw the photograph. Then you recognised Harry and the name of the other company, Asnæs Bilen.')
cap(46,181,'The two numbers    /    1992',green,11)
area(46,197,439,321,'#E6E4D9',None,4)
place('T92a',54,205,423,305)
ref(46,543,'Den røde lokalbog, page 240','T92a',288,green,12.7)
ref(331,543,'1990 advert','T90a',158,green,12.7)
cap(524,181,'Start at the bottom of the advert',rust,11)
txt(524,220,'Hørve   /   45 66 46',25,'T',ink,W-574)
area(524,235,619,56,'#F1ECE0',None,4)
place('T87',537,242,593,42)
prose(524,318,'The 1987 entry names Harry Jensen at Vallekildevej 18. The number begins with 03, as it does on the taxi in his 1988 photograph. In the later advert it begins with 53. The last six digits are the same.',W-582,14,19,'M',ink,4)
ref(524,386,'The 1987 directory','T87',174,green,12.6)
ref(714,386,'Harry in his taxi with reflectors','P88',300,green,12.6)
txt(524,436,'Asnæs   /   45 02 20',25,'T',ink,W-574)
area(524,451,619,55,'#F1ECE0',None,4)
place('T92',537,458,593,41)
ref(524,543,'Asnæsbilen, page 280','T92',215,green,12.6)
ref(760,543,'Both 1994 listings',10,211,green,12.6)
line(46,569,W-46,569)
cap(46,601,'What the advert offered',green,11)
prose(46,634,'Cars for five, seven or nine people. The line “Svarer hele døgnet” meant someone answered the telephone day and night. The advert names no driver. The two directory entries on the right supply the name.',466,14.8,20.5,'M',ink,6)
cap(563,601,'How early did he run them?',rust,11)
prose(563,634,'The newspaper index puts Harry Jensen near Hørve Lillebil in October 1985 and near Asnæsbilen in August 1986. Some matches repeat weekly. The pages are restricted. Their dates cannot tell us when he acquired either business.',W-613,14.8,20.5,'M',ink,6)
ref(563,749,'18 October 1985','H85i',145,green,12.7)
ref(718,749,'10 July 1986','H86i',140,green,12.7)
ref(865,749,'15 August 1986','A86i',150,green,12.7)
foot(22,10,32,'Harry and Marryon','Huset på Skolegade')

page=23
htop(23,'One house on Brogårdsvej','Niels and Yvonne   /   Gentofte, 1940–2011',
    'You remembered no. 55. The 1940 census puts Yvonne at no. 45. A small number in brackets ties the two addresses together.')
cap(46,179,'01   /   Start with the people',green,11)
area(46,194,327,119,'#E6E4D9',None,4)
place('G40Oc',53,200,313,107)
area(392,194,W-438,119,'#E6E4D9',None,4)
place('G40O',398,201,W-450,105)
ref(46,337,'The address on the census cover','G40Oc',320,green,12.6)
ref(392,337,'Georg, Ellen and Yvonne at no. 45 in 1940','G40O',410,green,12.6)
line(46,358,W-46,358,grey)
cap(46,388,'02   /   Find 30 r in the first line',rust,11)
area(46,404,438,114,'#E6E4D9',None,4)
place('K65',52,411,426,100)
ref(46,543,'1965   /   No. 45 in the street directory','K65',386,green,12.7)
cap(517,388,'03   /   Find the same plot number after the address',rust,11)
area(517,404,W-563,114,'#E6E4D9',None,4)
place('K11',524,411,W-577,100)
ref(517,543,'2011   /   No. 55 in the municipal planning record','K11',517,green,12.7)
line(46,567,W-46,567)
txt(46,604,'The neighbours stayed together',22.6,'T',ink,375)
prose(46,631,'In 1965 Niels and his mother-in-law Ellen both appear at no. 45. By 1969 Niels, a tailor and an agent all had the same phone numbers as in 1968, but the street number had gone up by ten.',340,13.8,18.7,'M',ink,6)
ref(46,758,'1968 directory','K68',142,green,12.5)
ref(193,758,'1969 directory','K69',161,green,12.5)
txt(414,604,'The house after the family',22.6,'T',ink,330)
prose(414,631,'In 2011 the school next door reported that it had acquired plot 30 r. The municipality described two dwellings. The following year the school proposed making the ground floor a kindergarten.',338,13.8,18.7,'M',ink,6)
ref(414,758,'Two dwellings','K11b',134,green,12.5)
ref(557,758,'The 2012 proposal','K12',176,green,12.5)
txt(784,604,'Another Grønbech nearby',22.6,'T',ink,W-826)
prose(784,631,'Niels’s uncle Hilbert, the baker who witnessed his parents’ wedding in 1915, lived on Brogårdsvej too. His 1954 burial record gives no. 15. This was a separate address on the same street.',W-835,13.8,18.7,'M',ink,6)
ref(784,758,'The 1915 wedding','R15',169,green,12.5)
ref(960,758,'Hilbert’s record','HT54',167,green,12.5)
foot(23,2,5,'The grandparents','Yvonne’s family')

page=24
htop(24,'Anna’s childhood on Funen','Marryon’s grandmother   /   Dreslette, 1875–1919',
    'Anna Jensen, your great-great-grandmother, spent part of her childhood in her grandparents’ household at Ungersbjerge.',rust)
cap(46,179,'The 1901 census   /   Ungersbjerge',rust,11)
area(46,194,313,199,'#E6E4D9',None,4)
place('DR01c',53,200,299,187)
area(379,194,W-425,131,'#E6E4D9',None,4)
place('DR01',387,201,W-441,117)
ref(46,417,'House 4, census no. 195','DR01c',300,green,12.7)
ref(379,349,'The four people in the house','DR01',323,green,12.7)
prose(379,382,'The birth date beside three-year-old Anna Jensen is 21 September 1897. The relationship column reads plejebarn, foster child. Her grandfather Christian Jensen was the head of the household. The census gives no reason for this arrangement.',W-439,14.4,19.5,'M',ink,4)
line(46,460,W-46,460)
cap(46,487,'The girl’s mother    /    Karen Jensen',rust,11)
area(46,502,517,106,'#E6E4D9',None,4)
place('DR97',52,508,505,94)
ref(46,630,'Anna’s birth in 1897','DR97',222,green,12.4)
prose(46,661,'Karen Jensen was unmarried. The entry places her with her father Christian in this same village. A birth in 1877 and confirmation in 1891 point to Karen’s mother, Kirsten Larsen.',512,14.1,19.2,'M',ink,5)
ref(46,760,'1875 wedding','DR75',130,green,12.4)
ref(184,760,'Karen’s birth','DR77',124,green,12.4)
ref(321,760,'Her confirmation','DRk',190,green,12.4)
cap(601,487,'Anna at fourteen',rust,11)
area(601,502,W-647,106,'#E6E4D9',None,4)
place('DR11',607,509,W-659,92)
ref(601,630,'Anna’s confirmation in 1911','DR11',291,green,12.4)
prose(601,661,'The priest repeats Anna’s birth and baptism dates and names Karen again. In 1919 Anna married Martin Daurehøj. Their son Christian Richard was the father named in Marryon’s birth record.',W-653,14.1,19.2,'M',ink,5)
ref(601,760,'The wedding','DR19w',139,green,12.4)
ref(747,760,'Christian Richard','DR19c',163,green,12.4)
ref(923,760,'Marryon’s birth','SB43',167,green,12.4)
foot(24,11,10,'Marryon’s family','Harry and Marryon')

page=25
htop(25,'Caroline’s family in two towns','Yvonne   /   Ringkøbing and Copenhagen, 1875–1883',
    'Caroline Jenny Andrea Mikkelsen was Yvonne’s grandmother. Two entries in the parish books put her in church with her brother Anton.')
cap(46,178,'Ringkøbing Church   /   22 August 1875',green,11)
area(46,194,586,134,'#E6E4D9',None,4)
place('RA74',53,200,572,122)
area(46,340,586,83,'#E6E4D9',None,4)
place('CR75',53,346,572,71)
ref(46,447,'Anton, no. 4 in the boys’ book','RA74',286,green,12.5)
ref(340,447,'Caroline, no. 5 in the girls’ book','CR75',278,green,12.5)
txt(666,216,'A Sunday shared',26,'T',ink,W-724)
prose(666,248,'Anton’s parents had him baptised at home in May 1874. The last date in his baptism column is when they presented him in church. Compare it with the date of Caroline’s baptism in the lower entry.',W-722,14.5,20,'M',ink,5)
txt(666,358,'When did they move?',23.5,'T',rust,W-724)
prose(666,387,'By December 1877, Thomas and Mathea had a baby at Todesgade 6 B in Copenhagen. A birth in 1879 places them at Bagergade 3.',W-722,14.5,20,'M',ink,4)
ref(666,458,'Todesgade in 1877','SJ77',190,green,12.2)
ref(866,458,'Bagergade in 1879','SJ79',195,green,12.2)
line(46,482,W-46,482)
cap(46,512,'Bagergade 3 B   /   1 February 1880',green,11)
area(46,528,645,185,'#E6E4D9',None,4)
place('CB80',53,534,631,173)
ref(46,740,'The census cover','CB80c',170,green,12.4)
ref(230,740,'Thomas and Mathea with five children','CB80',379,green,12.4)
txt(720,527,'Count the children',24,'T',ink,W-772)
prose(720,558,'Laurids, Georgine, Anton and Caroline were born in Ringkøbing. Only the youngest, Ferdinand, was born in Copenhagen. Caroline was four.',W-772,14.3,19.5,'M',ink,5)
prose(720,650,'The registers name at least nine children in all. One, Otto, was born in June 1881 and died in July. No census could have caught his short life.',W-772,14.3,19.5,'M',ink,5)
ref(720,752,'Otto’s birth','SJ81',120,green,12.5)
ref(851,752,'His burial','SJ81d',109,green,12.5)
ref(974,752,'Julie in 1883','SJ83',146,green,12.5)
foot(25,5,18,'Yvonne’s family','The Olsson name')

chapter(26,'Christian Richard’s fishing family','Marryon   /   Her father’s parents',
        'His father Martin and his grandfather Johan Frederik both appear as Pedersen in their birth entries. Both later used Daurehøj.',
        'christianD',[],'DR67',
        'A name written into the margin',
        'Johan Frederik was born to a fisherman in Brunshuse in 1867. A note added to his birth entry nearly half a century later records a certificate for Johan Frederik Daurehøj. It is dated 15 June 1916. His brothers’ birth entries carry the same date.',
        [('The brothers',31),('Martin’s baptism','DR94'),('Anna as a child',24),('The ship',29)])
chapter(27,'Sonja’s parents and grandparents','Marryon   /   Her mother’s parents',
        'Sonja Christiansen grew up on Funen. Her mother, Alma Augusta Rasmussen, was born across the Great Belt at Skuderløse on Zealand.',
        'sonjaC',[],'SB17',
        'Two grandmothers named Maren Kirstine',
        'When Hans Adolf and Alma Augusta married, the priest recorded their parents as well. Their mothers shared both given names. The birth entries distinguish Maren Kirstine Hansen, mother of Hans Adolf, from Maren Kirstine Jensen, mother of Alma Augusta.',
        [('Hans Adolf’s birth','SB95'),('Alma’s birth','TE93'),('Their wedding','SB17'),('Sonja’s birth','SB21')])

page=28
htop(28,'Marryon in two parish books','Your grandmother   /   Funen, 1943 and 1957',
    'You remembered Marion, a girl from Funen. You confirmed her identity after the search turned up these two entries for Marryon Daurehøj.',rust)
cap(47,183,'Sønderby   /   Births, girls   /   No. 2',rust,11)
area(46,200,720,196,'#E6E4D9',None,4)
place('SB43',51,204,710,188)
txt(797,231,'Born in Å',27,'H',ink)
prose(797,261,'The village appears as Aa. Marryon was born on 17 March 1943 and baptised on 25 April. The entry gives the birthdays of both parents, Christian Richard Daurehøj and Sonja Christiansen.',W-849,14.4,19.5,'M',ink,6)
ref(797,383,'Sønderby parish book','SB43',302,rust,12.7)
line(47,420,W-47,420)
cap(47,453,'Dreslette   /   Confirmations, girls   /   No. 9',rust,11)
area(46,470,W-92,171,'#E6E4D9',None,4)
place('DR57',54,477,W-108,157)
txt(47,683,'Fourteen years later',26,'H',ink)
prose(47,710,'At her confirmation on 7 April 1957, the parish recorded the same birthday, baptism and parents. The family now lived in Brunshuse. In the group photograph, look for no. 19, third seated from the right.',695,14.3,19,'M',ink,4)
ref(790,683,'The register','DR57',153,rust,13)
ref(961,683,'The group photograph','DRp',178,rust,13)
ref(790,720,'Her school photo','SS56',159,rust,13)
ref(961,720,'Her albums','DRbooks',172,rust,13)
ref(790,757,'Date heading','DR57d',160,rust,13)
ref(961,757,'Her parents’ stone','DRstone',170,rust,13)
foot(28,11,wall,'Marryon’s family','Whole tree')

page=29
htop(29,'From Viking to Bjerggade','Christian Richard’s childhood   /   Sønderborg, 1925–36',
     'In 1925, a census taker found Marryon’s father on a sailing vessel with his parents and his little sister. Five years later we can put them at a street address.',green)
cap(47,186,'01    /    Skibe i havnen     ·     Ships in port, 1925',green,11)
area(46,201,687,156,'#E6E4D9',None,4)
place('VK25',52,207,675,144)
txt(760,218,'A family of four',26,'H',ink)
prose(760,247,'Christian Richard was five. Alongside his name are his parents, Martin and Anna, and his sister Sigrid. In the space meant for the street name on the cover of form 1119 the clerk wrote “Galeas Viking, Sønderborg Havn”.',W-811,14.4,19.5,'M',ink,5)
ref(760,348,'Ship’s cover','VKc',156,green,12.9)
ref(936,348,'Names on board','VK25',190,green,12.9)
area(46,378,W-92,118,'#E6EDE6',None,4)
cap(65,407,'The ship’s signal',green,10.6)
txt(65,448,'NFDG',35,'T',ink)
txt(65,473,'Control number K 492',13.5,'M',muted)
line(266,397,266,477,'#C5CCBF')
prose(290,407,'Two ships named Viking appear one after the other in the 1925 list. Look for NFDG, the oak galease from Sønderborg formerly called Wilhelm. The owner changed from C. Agnhof in 1924 to M. Dauerhøj in 1925, a close match for Martin. The vessel is missing from this list in 1926. We do not know why.',W-359,14.1,18.7,'M',ink,3)
ref(290,476,'1924 register','VK24',178,green,12.5)
ref(477,476,'1925 register','VK25r',173,green,12.5)
ref(698,476,'1926 register','VK26r',178,green,12.5)
ref(899,476,'His family tree',26,206,green,12.5)
cap(47,534,'02    /    Bjerggade 25     ·     A side building, first floor, 1930',green,11)
area(46,551,687,144,'#E6E4D9',None,4)
place('VK30',52,557,675,132)
txt(760,569,'The same four names',26,'H',ink)
prose(760,599,'The first line gives Martin’s occupation as fisherman. It also places him at the same address a year earlier. The children’s confirmations in 1934 and 1936 give Bjerggade 25 again. Sigrid’s own entry spells her middle name Elise.',W-811,14.2,19.3,'M',ink,6)
ref(48,744,'Their address','VK30c',153,green,12.8)
ref(230,744,'1930 census','VK30',157,green,12.8)
ref(428,744,'Christian in 1934','VK34o',202,green,12.8)
ref(683,744,'Sigrid in 1936','VK36',166,green,12.8)
ref(926,744,'Sigrid’s baptism','VK22',190,green,12.8)
foot(29,11,wall,'Marryon’s family','Whole tree')

page=30
htop(30,'The four children from Løkken','Niels Christian’s father, aunt and uncles   /   Jutland and Copenhagen',
     'The last columns of the 1901 census count four living children and three who had died. These are the four who grew up.',rust)
cap(47,183,'Household 146     /     1 February 1901     ·     Furreby parish',rust,11)
area(46,195,W-92,160,'#E6E4D9',None,4)
place('L01a',52,201,W-104,148)
prose(47,382,'Christian, Ida and Axel were with their mother, Ane. Their older brother Hilbert had left the household. His baptism and his appearance at Christian’s wedding in 1915 connect him to the other three.',W-106,14.4,19.5,'M',ink,2)
for i,(name,year,occupation,body,items) in enumerate([
    ('Hilbert','1885–1954','Master baker','In 1915 he was a witness at Christian’s wedding. He served on Gentofte’s municipal council from 1921 to 1925. An archive portrait survives from his final year on the council.',[('Birth','L85'),('Portrait','P25'),('Wedding','R15')]),
    ('Christian','1887–1950','Saddler and upholsterer','He moved from Løkken to Ringkøbing and later to Gentofte. In 1940 his household included a second upholsterer, his son Niels Christian, your grandfather.',[('Birth','L87'),('Family','G40'),('The shop','P64')]),
    ('Ida','1889–1961','Chocolate worker','A Copenhagen register calls her Ida Grønbæk Nielsen and gives the occupation chokoladearbejderske. Her own card and her husband’s agree on the mezzanine at Oehlenschlægersgade 75.',[('Birth','L89'),('Her job','IG21'),('Home','IGh')]),
    ('Axel','Born 1891','Baker','The youngest brother followed Hilbert into baking. In 1922 he and Else Cathrine were recorded on Sankt Hans Gade in Nørrebro. The card gives the same birthday as his baptism.',[('Birth','L91a'),('Card','AG22'),('Else','AG22w')])
]):
    w=(W-92-3*14)/4
    x=46+i*(w+14)
    col=green if i==1 else rust
    area(x,432,w,315,'#E6EDE6' if i==1 else '#F1E9DA',None,5)
    cap(x+15,457,year,col,10.7)
    txt(x+15,495,name,31,'T',ink,w-30)
    txt(x+15,518,occupation,13.4,'B',col,w-26)
    line(x+15,535,x+w-15,535,'#C9CABC')
    prose(x+15,561,body,w-30,13.9,18.6,'M',ink,8)
    left=x+15
    for label,q in items:
        left+=ref(left,727,label,q,min(93,x+w-left-8),col,12.1)+17
ref(48,776,'Ane’s household','L01a',164,rust,12.6)
ref(249,776,'The earlier census','L90',193,rust,12.6)
ref(487,776,'The first Ida','L88d',163,rust,12.6)
ref(681,776,'The second Ida','IG61',161,rust,12.6)
ref(899,776,'Niels’s family tree',3,193,rust,12.6)
foot(30,17,wall,'The news from Løkken','Whole tree')

htop(31,'The day they became Daurehøj','Mother’s side   /   Brunshuse and Helnæs',
     'A clerk went back to three birth entries, fourteen years apart, and wrote the same date beside each brother’s name.',rust)
area(46,166,W-92,84,'#E7EEE5',None,4)
cap(63,192,'Båg Herredskontor',green,11.1)
txt(63,227,'15 June 1916',26,'T',green)
line(282,181,282,234,'#B3C9C2')
prose(303,196,'All three were sons of the fisherman Peder Pedersen and Anne Marie Johansen. The added notes record certificates issued in the name Daurehøj. Each birth originally appeared under Pedersen.',W-379,15.2,21,'M',ink,3)
for i,(who,year,detail,q) in enumerate([
    ('Johan Frederik','5 October 1867','Marryon’s great-grandfather','DR67'),
    ('Peder Christian','24 October 1869','Fisherman on Helnæs','DR69P'),
    ('Hans Carl','13 August 1881','Born in Brunshuse','DR81H')]):
    y=268+i*142
    if i:line(47,y-10,W-48,y-10,'#D6CAB7')
    cap(48,y+22,year,rust,11)
    txt(47,y+54,who,26,'T',ink,223)
    txt(48,y+78,detail,12.9,'M',muted,221)
    ref(48,y+106,'Open the register',q,207,green,12.3)
    area(286,y,W-332,122,'#EEEAE0',None,3)
    place(q,292,y+3,W-344,116)
txt(47,712,'A fourth name in another parish',23,'H',ink,423)
prose(47,738,'On Helnæs, Peder Christian’s daughter Petra was fifteen. In her birth entry the clerk crossed out Pedersen and wrote Daurehøj. Petra and Martin, Marryon’s grandfather, were first cousins.',W-409,13.6,18.3,'M',ink,3)
ref(864,711,'Petra’s name in 1900','HE00',253,rust,12.8)
ref(864,738,'Petra’s wedding, 1919','HE19',253,rust,12.8)
ref(864,765,'A story from her son','HE10',245,rust,12.8)
foot(31,26,wall,'The fishing family','Whole tree')

page=32
htop(page,'Harrys navn og huset på Skolegade','Harry og Marryon   /   Odsherred, 1980–1995',
     'På ét skøde står der Harry Frode Jensen. På et andet står der Harry Jensen. Telefonbøgerne fører os fra det ene hus til det andet.',rust)
x1=46
cw=(W-118)/2
x2=x1+cw+26
for x,head,title,src,colour0 in [
    (x1,'25. august 1980    /    Hørve By, 10ab','Vallekildevej 18','HF80',green),
    (x2,'22. november 1988    /    Hørve By, 10ef','Skolegade 13','Htitle',rust)]:
    cap(x,184,head,colour0,11)
    txt(x,221,title,29,'T',ink,cw)
    area(x,238,cw,181,'#EDE9DF',None,4)
    place(src,x+9,244,cw-18,169)
prose(x1,450,'Ved køberens navn læser vi Højbjergvej 4, Ordrup, 4540 Fårevejle. I 1985 optræder Harry Frode Jensen tæt på ordene vognmand og Hørve i to numre af avisen. I 1987 finder vi Harry Jensen og Hørve Lillebil på Vallekildevej 18. Din morfar hed derfor sandsynligvis også Frode.',cw-9,14.4,19.5,'M',ink,6)
ref(x1,566,'Skødet fra 1980','HF80',149,green,12.4)
ref(x1+161,566,'Avisen i 1985','HF85m',152,green,12.4)
ref(x1+307,566,'Telefonbogen i 1987','T87',199,green,12.4)
prose(x2,450,'Harry Jensen fik tinglyst et auktionsskøde på 423.000 kr. Tre uger senere blev han fotograferet i sin taxa. I 1990 stod Hørve Lillebil på Skolegade 13 i telefonbogen. Du husker, at Harry også boede her. Vi ved endnu ikke, præcis hvornår han flyttede ind.',cw-9,14.4,19.5,'M',ink,6)
ref(x2,566,'Skøde og skifte','Htitle',155,rust,12.4)
ref(x2+159,566,'Telefonbogen i 1990','T90h',176,rust,12.4)
ref(x2+358,566,'Harry i taxaen','P88',155,rust,12.4)
line(46,592,W-46,592)
for i,(head,body,target,label) in enumerate([
    ('Februar 1980','I avisregistret står Marryon Jensen tæt på Højbjergvej 4 og ordet »død«. Det kan være hendes dødsomtale. På skødet i august står Harry alene som køber.','M80HD','Avisen den 4. februar'),
    ('En mulig fødselsdag','En omtale af en 60-årsdag i august 1993 peger på en fødsel 11. august 1933. Vi har endnu ingen sikker fødselsdato og ingen navne på Harrys forældre.','H93wed','Avisen den 10. august'),
    ('Foråret 1995','En mulig nekrolog stod i avisen 1. maj. Den 8. juni blev offentlig skiftebehandling noteret på huset. Ingen af datoerne er en bekræftet dødsdato.','HS95','Avisen den 1. maj')]):
    x=46+i*(W-63)/3
    txt(x,629,head,23,'T',ink,340)
    prose(x,657,body,337,13.7,18.3,'M',ink,5)
    ref(x,762,label,target,293,green,12.4)
foot(page,10,wall,'Harry and Marryon','Whole tree')

page=wall
begin(wall,'All the branches at a glance',landscape(A0))
seal(113,108,38)
cap(185,97,'Our Danish family     /     The family tree',green,22)
txt(185,157,'Niels & Yvonne, Harry & Marryon',62,'T',ink)
txt(W-99,105,'Read from left to right. Each step leads to the parents.',28,'M',ink,align='right')
txt(W-99,150,'Select a name to open the corresponding family page.',23,'M',muted,align='right')
line(86,198,W-86,198,grey,1.9)
drawtree('you',set(),85,284,W-170,H-428,1.055,True)
line(87,H-119,W-87,H-119,grey,1.9)
key(99,H-67,1.9)
txt(894,H-67,'Living people appear by role. The four grandparents’ death years are family recollections or estimates.',19.5,'M',muted,W-1580)
ref(W-590,H-67,'Back to contents',1,235,green,21)
cap(W-98,H-67,f'Private     /     {wall} of {wall}',muted,19,align='right')
c.showPage()
required={k for k,p in P.items() if not p.get('relative')}
assert required<=chap.keys(), ('Missing chapter',required-chap.keys())
assert all(k in visited for k in required)
c.save()
from pypdf import PdfReader, PdfWriter
from pypdf.generic import NameObject
from io import BytesIO
poster_pdf=out/'Stamtrae.pdf'
atlas_reader=PdfReader(pdf)
poster_writer=PdfWriter()
poster_page=atlas_reader.pages[-1]
poster_page.pop(NameObject('/Annots'),None)
overlay_data=BytesIO()
overlay=Canvas(overlay_data,pagesize=(W,H),pageCompression=1)
overlay.setFillColor(HexColor(paper))
overlay.rect(W-1050,H-174,970,55,fill=1,stroke=0)
overlay.rect(W-670,30,360,70,fill=1,stroke=0)
overlay.setFillColor(HexColor(muted))
overlay.setFont('M',23)
overlay.drawRightString(W-99,H-150,'Kilder og familiekapitler findes i familieatlasset.')
overlay.save()
overlay_data.seek(0)
poster_page.merge_page(PdfReader(overlay_data).pages[0])
poster_writer.add_page(poster_page)
poster_writer.add_metadata({
    '/Title':'Niels & Yvonne, Harry & Marryon | Stamtræ',
    '/Author':'Privat familiehistorie',
    '/Subject':'A0-stamtræ med 133 direkte aner',
})
with poster_pdf.open('wb') as stream:poster_writer.write(stream)
print('Atlas covers',len(required),'direct ancestors,',len(contents)+1,'pages,',pdf.stat().st_size,'bytes; poster',poster_pdf.stat().st_size,'bytes')
