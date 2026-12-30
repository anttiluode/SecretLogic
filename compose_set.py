"""Fixed demonstrations and answer keys. All queries read one token."""

from op_data import train


def rows(s):
    return [a.split() for a in s.split(",")]


donors = {
    "Opposite": train,
    "Plural": rows(
        "cat cats,dog dogs,book books,game games,tree trees,pen pens,hand hands,key keys"
    ),
    "Past": rows(
        "look looked,play played,write wrote,run ran,walk walked,eat ate,see saw,work worked"
    ),
    "French": rows(
        "house maison,cat chat,dog chien,book livre,water eau,red rouge,black noir,white blanc"
    ),
    "General": rows(
        "dog animal,banana fruit,truck vehicle,guitar instrument,rose flower,oak tree,shark fish,red color"
    ),
    "Specific": rows(
        "animal dog,fruit banana,vehicle truck,instrument guitar,flower rose,tree oak,fish shark,color red"
    ),
}
# source, first key, reverse-first key, final key
cases = {
    "Opposite + Opposite": rows(
        "true false false true,light heavy heavy light,high low low high,good bad bad good,tall short short tall,small large large small,happy sad sad happy,open closed closed open,strong weak weak strong,rich poor poor rich,inside outside outside inside,left right right left"
    ),
    "Opposite + Plural": rows(
        "friend enemy friends enemies,enemy friend enemies friends,winner loser winners losers,boy girl boys girls,king queen kings queens,man woman men women,husband wife husbands wives,brother sister brothers sisters,son daughter sons daughters,parent child parents children,question answer questions answers,hero villain heroes villains"
    ),
    "Opposite + Past": rows(
        "win lose won lost,lose win lost won,give take gave took,take give took gave,buy sell bought sold,sell buy sold bought,push pull pushed pulled,open close opened closed,come leave came left,accept reject accepted rejected,build destroy built destroyed,remember forget remembered forgot"
    ),
    "General + Plural": rows(
        "cat animal cats animals,apple fruit apples fruits,car vehicle cars vehicles,wolf animal wolves animals,bear animal bears animals,bike vehicle bikes vehicles,blue color blues colors,lion animal lions animals,bus vehicle buses vehicles,orange fruit oranges fruits,boat vehicle boats vehicles,horse animal horses animals"
    ),
}
extra = {
    "French": rows(
        "day jour,night nuit,friend ami,green vert,name nom,world monde,life vie,man homme"
    ),
    "Specific": rows("country,city,sport,food,language,planet,metal,tool"),
}
if __name__ == "__main__":
    from op_data import vocabulary
    import sys

    t, ids, words = vocabulary(sys.argv[1])
    print(
        {
            k: [
                w
                for a in v
                for w in a
                if len(t.encode(" " + w).ids) != 1 or w not in words
            ]
            for k, v in {**donors, **cases, **extra}.items()
        }
    )
