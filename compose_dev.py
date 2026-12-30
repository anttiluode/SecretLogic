"""Post-hoc calibration only. No composition scores used for selection."""

from compose_set import rows

dev = {
    "Plural": rows(
        "chair chairs,bird birds,road roads,wall walls,bed beds,river rivers,star stars,ball balls"
    ),
    "Past": rows(
        "jump jumped,call called,read read,move moved,hold held,drink drank,find found,break broke"
    ),
    "General": rows(
        "tiger animal,train vehicle,lemon fruit,green color,drum instrument,mouse animal,plane vehicle,grape fruit"
    ),
    "French": rows(
        "good bon,street rue,sea mer,city ville,woman femme,time temps,small petit,large grand"
    ),
}
if __name__ == "__main__":
    import sys
    from op_data import vocabulary

    t, ids, words = vocabulary(sys.argv[1])
    print([w for case in dev.values() for r in case for w in r if w not in words])
