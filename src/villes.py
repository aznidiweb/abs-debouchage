# Grandes villes de Wallonie et de Flandre : pages d'atterrissage pour les annonces Google Ads.
# (nom FR, nom NL, région, province FR, province NL, codes postaux, villes voisines FR, villes voisines NL)
# Région : "wal" = annonces en français, "vl" = annonces en néerlandais.
VILLES = [
    ("Liège", "Luik", "wal", "province de Liège", "provincie Luik", ["4000", "4020", "4030"], ["Seraing", "Herstal", "Ans", "Flémalle"], ["Seraing", "Herstal", "Ans", "Flémalle"]),
    ("Charleroi", "Charleroi", "wal", "Hainaut", "Henegouwen", ["6000", "6001", "6010", "6020"], ["Châtelet", "Fleurus", "Montigny-le-Tilleul", "Courcelles"], ["Châtelet", "Fleurus", "Montigny-le-Tilleul", "Courcelles"]),
    ("Namur", "Namen", "wal", "province de Namur", "provincie Namen", ["5000", "5100"], ["Gembloux", "Andenne", "Profondeville", "La Bruyère"], ["Gembloux", "Andenne", "Profondeville", "La Bruyère"]),
    ("Mons", "Bergen", "wal", "Hainaut", "Henegouwen", ["7000", "7011", "7012"], ["Quaregnon", "Saint-Ghislain", "Frameries", "Jurbise"], ["Quaregnon", "Saint-Ghislain", "Frameries", "Jurbeke"]),
    ("La Louvière", "La Louvière", "wal", "Hainaut", "Henegouwen", ["7100"], ["Binche", "Manage", "Morlanwelz", "Le Rœulx"], ["Binche", "Manage", "Morlanwelz", "Le Rœulx"]),
    ("Tournai", "Doornik", "wal", "Hainaut", "Henegouwen", ["7500"], ["Antoing", "Péruwelz", "Leuze-en-Hainaut", "Mouscron"], ["Antoing", "Péruwelz", "Leuze-en-Hainaut", "Moeskroen"]),
    ("Verviers", "Verviers", "wal", "province de Liège", "provincie Luik", ["4800"], ["Dison", "Pepinster", "Spa", "Theux"], ["Dison", "Pepinster", "Spa", "Theux"]),
    ("Wavre", "Waver", "wal", "Brabant wallon", "Waals-Brabant", ["1300"], ["Ottignies-Louvain-la-Neuve", "Rixensart", "Grez-Doiceau", "Chaumont-Gistoux"], ["Ottignies-Louvain-la-Neuve", "Rixensart", "Graven", "Chaumont-Gistoux"]),
    ("Nivelles", "Nijvel", "wal", "Brabant wallon", "Waals-Brabant", ["1400"], ["Braine-l'Alleud", "Waterloo", "Tubize", "Genappe"], ["Eigenbrakel", "Waterloo", "Tubeke", "Genepiën"]),
    ("Arlon", "Aarlen", "wal", "province de Luxembourg", "provincie Luxemburg", ["6700"], ["Messancy", "Aubange", "Attert", "Habay"], ["Messancy", "Aubange", "Attert", "Habay"]),
    ("Anvers", "Antwerpen", "vl", "province d'Anvers", "provincie Antwerpen", ["2000", "2018", "2060", "2100"], ["Mortsel", "Edegem", "Schoten", "Wijnegem"], ["Mortsel", "Edegem", "Schoten", "Wijnegem"]),
    ("Gand", "Gent", "vl", "Flandre-Orientale", "Oost-Vlaanderen", ["9000", "9030", "9040", "9050"], ["Merelbeke", "Destelbergen", "Lochristi", "De Pinte"], ["Merelbeke", "Destelbergen", "Lochristi", "De Pinte"]),
    ("Bruges", "Brugge", "vl", "Flandre-Occidentale", "West-Vlaanderen", ["8000", "8200", "8310"], ["Oostkamp", "Damme", "Jabbeke", "Zedelgem"], ["Oostkamp", "Damme", "Jabbeke", "Zedelgem"]),
    ("Louvain", "Leuven", "vl", "Brabant flamand", "Vlaams-Brabant", ["3000", "3001", "3010", "3012"], ["Herent", "Bertem", "Kortenberg", "Holsbeek"], ["Herent", "Bertem", "Kortenberg", "Holsbeek"]),
    ("Malines", "Mechelen", "vl", "province d'Anvers", "provincie Antwerpen", ["2800"], ["Bonheiden", "Sint-Katelijne-Waver", "Willebroek", "Duffel"], ["Bonheiden", "Sint-Katelijne-Waver", "Willebroek", "Duffel"]),
    ("Alost", "Aalst", "vl", "Flandre-Orientale", "Oost-Vlaanderen", ["9300"], ["Erpe-Mere", "Lede", "Denderleeuw", "Haaltert"], ["Erpe-Mere", "Lede", "Denderleeuw", "Haaltert"]),
    ("Courtrai", "Kortrijk", "vl", "Flandre-Occidentale", "West-Vlaanderen", ["8500"], ["Harelbeke", "Kuurne", "Wevelgem", "Menin"], ["Harelbeke", "Kuurne", "Wevelgem", "Menen"]),
    ("Hasselt", "Hasselt", "vl", "Limbourg", "Limburg", ["3500"], ["Diepenbeek", "Zonhoven", "Herk-de-Stad", "Lummen"], ["Diepenbeek", "Zonhoven", "Herk-de-Stad", "Lummen"]),
    ("Genk", "Genk", "vl", "Limbourg", "Limburg", ["3600"], ["As", "Zutendaal", "Houthalen-Helchteren", "Maasmechelen"], ["As", "Zutendaal", "Houthalen-Helchteren", "Maasmechelen"]),
    ("Ostende", "Oostende", "vl", "Flandre-Occidentale", "West-Vlaanderen", ["8400"], ["Bredene", "Middelkerke", "Oudenburg", "Gistel"], ["Bredene", "Middelkerke", "Oudenburg", "Gistel"]),
    ("Saint-Nicolas", "Sint-Niklaas", "vl", "Flandre-Orientale", "Oost-Vlaanderen", ["9100"], ["Temse", "Beveren", "Waasmunster", "Stekene"], ["Temse", "Beveren", "Waasmunster", "Stekene"]),
    ("Roulers", "Roeselare", "vl", "Flandre-Occidentale", "West-Vlaanderen", ["8800"], ["Izegem", "Ledegem", "Hooglede", "Moorslede"], ["Izegem", "Ledegem", "Hooglede", "Moorslede"]),
]

# 30/12/2026 : contenu propre à chaque ville de la pub (localités et codes postaux vérifiés : Union des Villes et Communes de Wallonie, geneawiki).
# nom FR -> (localités avec code postal, organisme d'épuration agréé, phrase propre FR, phrase propre NL)
LOCALITES = {
 "Mons": ([("Mons", "7000"), ("Ghlin", "7011"), ("Jemappes", "7012"), ("Flénu", "7012"), ("Nimy", "7020"), ("Maisières", "7020"), ("Havré", "7021"), ("Hyon", "7022"), ("Harmignies", "7022"), ("Harveng", "7022"), ("Mesvin", "7022"), ("Nouvelles", "7022"), ("Ciply", "7024"), ("Saint-Symphorien", "7030"), ("Villers-Saint-Ghislain", "7031"), ("Spiennes", "7032"), ("Cuesmes", "7033"), ("Obourg", "7034"), ("Saint-Denis", "7034")],
   "IDEA", "La commune de Mons réunit 19 anciennes communes, de Jemappes et Flénu à Obourg et Havré.", "De gemeente Bergen verenigt 19 voormalige gemeenten, van Jemappes en Flénu tot Obourg en Havré."),
 "Charleroi": ([("Charleroi", "6000"), ("Marcinelle", "6001"), ("Couillet", "6010"), ("Dampremy", "6020"), ("Goutroux", "6030"), ("Marchienne-au-Pont", "6030"), ("Monceau-sur-Sambre", "6031"), ("Mont-sur-Marchienne", "6032"), ("Jumet", "6040"), ("Gosselies", "6041"), ("Lodelinsart", "6042"), ("Ransart", "6043"), ("Roux", "6044"), ("Gilly", "6060"), ("Montignies-sur-Sambre", "6061")],
   "Igretec", "Charleroi compte 15 sections, de Gosselies au nord à Marcinelle au sud, chacune avec ses rues et son code postal.", "Charleroi telt 15 deelgemeenten, van Gosselies in het noorden tot Marcinelle in het zuiden."),
 "Namur": ([("Namur", "5000"), ("Beez", "5000"), ("Belgrade", "5001"), ("Saint-Servais", "5002"), ("Saint-Marc", "5003"), ("Bouge", "5004"), ("Champion", "5020"), ("Daussoulx", "5020"), ("Flawinne", "5020"), ("Malonne", "5020"), ("Suarlée", "5020"), ("Temploux", "5020"), ("Vedrin", "5020"), ("Boninne", "5021"), ("Cognelée", "5022"), ("Gelbressée", "5024"), ("Marche-les-Dames", "5024"), ("Jambes", "5100"), ("Dave", "5100"), ("Naninne", "5100"), ("Wépion", "5100"), ("Wierde", "5100"), ("Erpent", "5101"), ("Lives-sur-Meuse", "5101"), ("Loyers", "5101")],
   "Inasep", "La commune de Namur va bien au-delà du centre : 25 localités, de Temploux à Marche-les-Dames et de Vedrin à Wépion.", "De gemeente Namen is veel groter dan het centrum: 25 deelgemeenten, van Temploux tot Marche-les-Dames en van Vedrin tot Wépion."),
 "Tournai": ([("Tournai", "7500"), ("Ere", "7500"), ("Saint-Maur", "7500"), ("Orcq", "7501"), ("Esplechin", "7502"), ("Froyennes", "7503"), ("Froidmont", "7504"), ("Willemeau", "7506"), ("Ramegnies-Chin", "7520"), ("Templeuve", "7520"), ("Chercq", "7521"), ("Blandain", "7522"), ("Hertain", "7522"), ("Lamain", "7522"), ("Marquain", "7522"), ("Gaurain-Ramecroix", "7530"), ("Havinnes", "7531"), ("Béclers", "7532"), ("Thimougies", "7533"), ("Barry", "7534"), ("Maulde", "7534"), ("Vaulx", "7536"), ("Vezon", "7538"), ("Kain", "7540"), ("Melles", "7540"), ("Quartes", "7540"), ("Rumillies", "7540"), ("Mont-Saint-Aubert", "7542"), ("Mourcourt", "7543"), ("Warchin", "7548")],
   "Ipalle", "Autour du centre, Tournai compte 29 villages, comme Kain, Templeuve ou Gaurain-Ramecroix. C'est la commune la plus étendue de Belgique.", "Rond het centrum telt Doornik 29 dorpen, zoals Kain, Templeuve en Gaurain-Ramecroix. Het is de uitgestrektste gemeente van België."),
 "Nivelles": ([("Nivelles", "1400"), ("Monstreux", "1400"), ("Baulers", "1401"), ("Thines", "1402"), ("Bornival", "1404")],
   "in BW", "En plus de la ville, la commune de Nivelles comprend quatre villages : Baulers, Bornival, Monstreux et Thines.", "Naast de stad zelf telt de gemeente Nijvel vier dorpen: Baulers, Bornival, Monstreux en Thines."),
 "La Louvière": ([("La Louvière", "7100"), ("Besonrieux", "7100"), ("Haine-Saint-Paul", "7100"), ("Haine-Saint-Pierre", "7100"), ("Saint-Vaast", "7100"), ("Trivières", "7100"), ("Boussoit", "7110"), ("Houdeng-Aimeries", "7110"), ("Houdeng-Goegnies", "7110"), ("Maurage", "7110"), ("Strépy-Bracquegnies", "7110")],
   "IDEA", "La Louvière réunit 11 localités, des deux Houdeng à Haine-Saint-Pierre et Strépy-Bracquegnies.", "La Louvière verenigt 11 deelgemeenten, van de twee Houdengs tot Haine-Saint-Pierre en Strépy-Bracquegnies."),
}
