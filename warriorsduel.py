#!/bin/python3

import sys
import copy
import math

def chanceToInjure(attack, defender):
    
    ws=attack["ws"]
    S=attack["S"]
    ap=attack["ap"]
    ab=attack["armourBane"]

    def_ws=defender["def_ws"]
    T=defender["T"]
    armour=defender["armour"]
    ward=defender["ward"]
    if "conditionalWards" in defender:
        if "magical" not in attack or attack["magical"]==False and "nonmagical" in defender["conditionalWards"] and defender["conditionalWards"]["nonmagical"] < ward:
            ward=defender["conditionalWards"]["nonmagical"]
        if S>=5 and "S5" in defender["conditionalWards"] and defender["conditionalWards"]["S5"] < ward:
            ward=defender["conditionalWards"]["S5"]
        if S>=5 and "magical" not in attack or attack["magical"]==False and "nonmagicalS5" in defender["conditionalWards"] and defender["conditionalWards"]["nonmagicalS5"] < ward:
            ward=defender["conditionalWards"]["nonmagicalS5"]
        if "flaming" in attack and attack["flaming"]==True and "flaming" in defender["conditionalWards"] and defender["conditionalWards"]["flaming"] < ward:
            ward=defender["conditionalWards"]["flaming"]
    regen=defender["regen"]

    if "stomp" in attack and attack["stomp"]==True or "deathblow" in attack and attack["deathblow"]==True:
        chanceToHit=1
    else:
        chanceRerollSixs=0
        if "markOfNurgle" in defender and defender["markOfNurgle"]==True:
            chanceRerollSixs=1
        
        chanceRerollOnes=0
        if "guardiansOfTheTemple" in attack and attack["guardiansOfTheTemple"]==True or "innerCircle" in attack and attack["innerCircle"]==True or "fieryHeart" in attack and attack["fieryHeart"]==True in attack or "ithilmarWeapons" in attack and attack["ithilmarWeapons"]==True or 'kinbandAtylwyth' in attack and attack["kinbandAtylwyth"]==True:
            chanceRerollOnes=1
        elif "primalFury" in attack:
            match attack["primalFury"]:
                case 2: 
                    chanceRerollOnes=1/36
                case 3: 
                    chanceRerollOnes=3/36
                case 4: 
                    chanceRerollOnes=6/36
                case 5: 
                    chanceRerollOnes=10/36
                case 6: 
                    chanceRerollOnes=15/36
                case 7: 
                    chanceRerollOnes=21/36
                case 8: 
                    chanceRerollOnes=26/36
                case 9: 
                    chanceRerollOnes=30/36
                case 10: 
                    chanceRerollOnes=33/36
                case 11: 
                    chanceRerollOnes=35/36
                case 12: 
                    chanceRerollOnes=1
                case _:
                    raise TypeError("invalid primal fury leadership value")
        
        chanceRerollMisses=0
        if "hatred" in attack:
            for hated in attack["hatred"]:
                if hated=="all" or hated in defender and defender[hated]==True:
                    chanceRerollMisses=1
        
        chanceModToHit=[[1,0,0]]
        if "fear" in defender and defender["fear"]==True:
            #unclear how unit strength is determined for this challenge, but I gave warband for primal fury, so I'll calculate for the case where fear is relevant
            #fortunately wolves of the sea don't get any elves or goblins as allies, so I can safely ignore fear of elves
            chanceModToHit.append([attack["ldFailChance"],0,-1])
        if "wovenMist" in defender and defender["wovenMist"]==True:
            #note that this may not work with woven fear since I haven't factored in how 6's always hit
            chanceModToHit.append([1,0,-1])
        if "fear" in defender and defender["fear"]==True and "wovenMist" in defender and defender["wovenMist"]==True:
            raise ValueError("invalid combination of fear and wovenMist")

        chanceToHit=0
        totalChance=0
        for i in range(1, int(math.pow(2, len(chanceModToHit)))): #1 is the base to hit chance, so that always applies
            chanceMod=1
                
            if ws > def_ws*2:
                # on a 2
                HitsOn=5
            elif ws > def_ws:
                # on a 3
                HitsOn=4
            elif ws*2 >= def_ws:
                # on a 4
                HitsOn=3
            else:
                # on a 5
                HitsOn=2
                
            for j in range(0, len(chanceModToHit)):
                if (i>>j) & 1: #check jth bit of i to see if we should treat this applies or not
                    HitsOn=HitsOn+chanceModToHit[j][2]
                    chanceMod=chanceMod*chanceModToHit[j][0]
                else:
                    chanceMod=chanceMod*(1-chanceModToHit[j][0])

            chanceToHit=chanceToHit+chanceMod*((chanceRerollOnes/6)*(HitsOn/6)+((1-(1-((chanceRerollMisses*(6-HitsOn))/6))*(1-(chanceRerollOnes/6)))*(HitsOn/6))+((HitsOn-chanceRerollSixs)/6)+((HitsOn*chanceRerollSixs)/36))

    chanceRerollWound=0
    chanceRerollWoundOnes=0
    chanceRerollWoundSixs=0
    if "fieryHeart" in attack and attack["fieryHeart"]==True:
        chanceRerollWoundOnes=1

    chanceModifiedStrength=[[1, 0]] #base strength
    if "poison" in attack and attack["poison"]==True:
        chanceModifiedStrength.append([1/HitsOn, 2])

    woundChances=[]
    #check every possible combination, treating the value of each bit of i as whether an entry in chanceModifiedStrength applies or doesn't, probably could be a lot more efficient
    for i in range(1, int(math.pow(2, len(chanceModifiedStrength)))): #start at 1 because we can skip the 0 case, we know the base strength will always apply
        chanceModS=1
        modS=S
        for j in range(0, len(chanceModifiedStrength)):
            if (i>>j) & 1: #check jth bit of i to see if we should treat this applies or not
                modS=modS+chanceModifiedStrength[j][1]
                chanceModS=chanceModS*chanceModifiedStrength[j][0]
            else:
                chanceModS=chanceModS*(1-chanceModifiedStrength[j][0])

        if modS-2>=T:
            #on a 2
            woundsOn=2
        elif modS+2>T:
            #on a 3 if S-1=T, 4 if S=T, 5 if S+1=T
            woundsOn=3+S-T
        elif modS>T-6:
            #on a 6
            woundsOn=6
        else:
            woundsOn=7
            woundChance=0

        if woundsOn<=6:
            woundChance=(chanceRerollWoundOnes/6)*(woundsOn/6)+((1-(1-((chanceRerollWound*(6-woundsOn))/6))*(1-(chanceRerollWoundOnes/6)))*(woundsOn/6))+((woundsOn-chanceRerollWoundSixs)/6)+((woundsOn*chanceRerollWoundSixs)/36)

        if woundChance<.5 and "slayer" in attack and attack["slayer"]==True:
            woundChance=.5

        woundChances.append([chanceModS, woundChance])

    chanceToWound=0
    chanceArmourBane=0
    for k in range(0, len(woundChances)):
        chanceToWound=chanceToWound+chanceToHit*(woundChances[k][0]*woundChances[k][1])
        if woundChances[k][0]>0:
            chanceArmourBane=chanceArmourBane+(1/woundChances[k][0])

    chanceNoRegen=0
    if "cleavingBlow" in attack and attack["cleavingBlow"]==True:
        ab=7+ap-armour
        chanceNoRegen=chanceArmourBane


    chanceRerollArmourOnes=0
    if 'gromrilArmour' in defender and defender['gromrilArmour']==True or 'defensiveStance' in defender and defender['defensiveStance']==True:
        chanceRerollArmourOnes=1


    chanceUnsaved=chanceToWound
    if armour-ap<=6:
        if armour-ap>6:
            failChance=1
        else:
            failChance=(armour-ap-1)/6
        if armour-ap+ab>6:
            baneFailChance=1
        else:
            baneFailChance=(armour-ap+ab-1)/6
        chanceArmourFails=((failChance*(1-chanceArmourBane))+(baneFailChance*chanceArmourBane))
        chanceArmourFails=(1-((1-chanceArmourFails)+((1-chanceArmourFails)*(chanceRerollArmourOnes/6))))
        chanceUnsaved=chanceUnsaved*chanceArmourFails
    if ward<=6:
        chanceUnsaved=chanceUnsaved*((ward-1)/6)
    if regen<=6:
        chanceUnsaved=chanceUnsaved*((((regen-1)/6)*(1-chanceNoRegen))+chanceNoRegen)

    if "randomAttacks" in attack:
        chanceSum=0
        optionCount=0
        for count in attack["randomAttacks"]:
            optionCount=optionCount+1
            chanceSum=chanceSum+1-pow(1-chanceUnsaved, count)
        chanceUnsaved=chanceSum/optionCount

    return chanceUnsaved

def combatRound(wolf,opponent):
    chanceWon=0
    chanceLost=0
    chanceDraw=0
    chanceOngoing=1
   
    attacks={0: [], 1: [], 2: [], 3: [], 4: [], 5: [], 6: [], 7: [], 8: [], 9: [], 10: [], 11: []}
    for attack in wolf["A"]:
        attack.update({"combatant": "wolf"})
        attacks[attack["I"]].append(attack)
    for attack in opponent["A"]:
        attack.update({"combatant": "opponent"})
        attacks[attack["I"]].append(attack)

    for obj in [wolf, opponent]:
        for defense in [["armour", 7], ["ward", 7], ["regen", 7]]:
            obj.setdefault(defense[0], defense[1])
    for init in attacks:
        for attack in attacks[init]:
            for offense in [["ap", 0], ["armourBane", 0]]:
                attack.setdefault(offense[0], offense[1])

    for i in range(11, -1, -1):
        chanceWolfMissed=1
        chanceOpponentMissed=1
        for attack in attacks[i]:
            if attack["combatant"] == "wolf":
                chanceWolfMissed=chanceWolfMissed*(1-chanceToInjure(attack, opponent))
            elif attack["combatant"] == "opponent":
                chanceOpponentMissed=chanceOpponentMissed*(1-chanceToInjure(attack, wolf))
            else:
                raise TypeError("interal error, invalid combatant")
        chanceWon=chanceWon+(chanceOngoing*((1-chanceWolfMissed)*chanceOpponentMissed))
        chanceLost=chanceLost+(chanceOngoing*(chanceWolfMissed*(1-chanceOpponentMissed)))
        chanceDraw=chanceDraw+(chanceOngoing*((1-chanceWolfMissed)*(1-chanceOpponentMissed)))
        chanceOngoing=1-chanceWon-chanceLost-chanceDraw

    return [chanceWon, chanceLost, chanceDraw, chanceOngoing]

def simulateDuelInstance(baseWolf, baseOpponent):
    wolf=copy.deepcopy(baseWolf)
    opponent=copy.deepcopy(baseOpponent)

    if 'fear' in opponent and opponent['fear']==True and 'wildwoodGuardiansA' in wolf:
        wolf["A"].append(wolf["wildwoodGuardiansA"])
    
    if 'fear' in wolf and wolf['fear']==True and 'wildwoodGuardiansA' in opponent:
        opponent["A"].append(opponent["wildwoodGuardiansA"])

    firstRoundWolf=copy.deepcopy(wolf)
    if "cultHound" in wolf and wolf["cultHound"]==True:
        firstRoundWolf.update({"def_ws": firstRoundWolf["def_ws"]+1})
        for i in range(len(firstRoundWolf["A"])):
            firstRoundWolf["A"][i].update({"ws": firstRoundWolf["A"][i]["ws"]+1})
    if "cultCrow" in wolf and wolf["cultCrow"]==True:
        firstRoundWolf.update({"T": firstRoundWolf["T"]+1})
    if "cultSerpent" in wolf and wolf["cultSerpent"]==True:
        for i in range(len(firstRoundWolf["A"])):
            firstRoundWolf["A"][i].update({"poison": True})
    if "cultRaptor" in wolf and wolf["cultRaptor"]==True:
        if "conditionalWards" not in firstRoundWolf:
           firstRoundWolf.update({"conditionalWards": {}})
        if "nonmagical" not in firstRoundWolf["conditionalWards"] or firstRoundWolf["conditionalWards"]["nonmagical"]>6:
           firstRoundWolf["conditionalWards"].update({"nonmagical": 6})
    secondRoundWolf=copy.deepcopy(firstRoundWolf)
    if "markOfSlaanesh" in wolf and wolf["markOfSlaanesh"]==True:
        firstRoundWolf.update({"I": firstRoundWolf["I"]+1})
        for i in range(len(firstRoundWolf["A"])):
            firstRoundWolf["A"][i].update({"I": firstRoundWolf["A"][i]["I"]+1})
    if "fieryHeart" in wolf and wolf["fieryHeart"]==True:
        firstRoundWolf.update({"I": firstRoundWolf["I"]+1})
        for i in range(len(firstRoundWolf["A"])):
            firstRoundWolf["A"][i].update({"I": firstRoundWolf["A"][i]["I"]+1})
    if "elvenReflexes" in wolf and wolf["elvenReflexes"]==True:
        firstRoundWolf.update({"I": firstRoundWolf["I"]+1})
        for i in range(len(firstRoundWolf["A"])):
            if "mount" not in firstRoundWolf["A"][i] or firstRoundWolf["A"][i]["mount"]==False:
                firstRoundWolf["A"][i].update({"I": firstRoundWolf["A"][i]["I"]+1})
    if "martialProwess" in wolf and wolf["martialProwess"]==True:
        firstRoundWolf.update({"def_ws": firstRoundWolf["def_ws"]+1})
        for i in range(len(firstRoundWolf["A"])):
            firstRoundWolf["A"][i].update({"ws": firstRoundWolf["A"][i]["ws"]+1})
    if "hatred" in wolf:
        for hated in wolf["hatred"]:
            for i in range(len(firstRoundWolf["A"])):
                if "hatred" not in firstRoundWolf["A"][i]:
                    firstRoundWolf["A"][i]["hatred"]=[]
                firstRoundWolf["A"][i]["hatred"].append(hated)

    firstRoundOpp=copy.deepcopy(opponent)
    if "cultHound" in opponent and opponent["cultHound"]==True:
        firstRoundOpp.update({"def_ws": firstRoundOpp["def_ws"]+1})
        for i in range(len(firstRoundOpp["A"])):
            firstRoundOpp["A"][i].update({"ws": firstRoundOpp["A"][i]["ws"]+1})
    if "cultCrow" in opponent and opponent["cultCrow"]==True:
        firstRoundOpp.update({"T": firstRoundOpp["T"]+1})
    if "cultSerpent" in opponent and opponent["cultSerpent"]==True:
        for i in range(len(firstRoundOpp["A"])):
            firstRoundOpp["A"][i].update({"poison": True})
    if "cultRaptor" in opponent and opponent["cultRaptor"]==True:
        if "conditionalWards" not in firstRoundOpp:
           firstRoundOpp.update({"conditionalWards": {}})
        if "nonmagical" not in firstRoundOpp["conditionalWards"] or firstRoundOpp["conditionalWards"]["nonmagical"]>6:
           firstRoundOpp["conditionalWards"].update({"nonmagical": 6})
    secondRoundOpp=copy.deepcopy(firstRoundOpp)
    if "markOfSlaanesh" in opponent and opponent["markOfSlaanesh"]==True:
        firstRoundOpp.update({"I": firstRoundOpp["I"]+1})
        for i in range(len(firstRoundOpp["A"])):
            firstRoundOpp["A"][i].update({"I": firstRoundOpp["A"][i]["I"]+1})
    if "fieryHeart" in opponent and opponent["fieryHeart"]==True:
        firstRoundOpp.update({"I": firstRoundOpp["I"]+1})
        for i in range(len(firstRoundOpp["A"])):
            firstRoundOpp["A"][i].update({"I": firstRoundOpp["A"][i]["I"]+1})
    if "elvenReflexes" in opponent and opponent["elvenReflexes"]==True:
        firstRoundOpp.update({"I": firstRoundOpp["I"]+1})
        for i in range(len(firstRoundOpp["A"])):
            if "mount" not in firstRoundOpp["A"][i] or firstRoundOpp["A"][i]["mount"]==False:
                firstRoundOpp["A"][i].update({"I": firstRoundOpp["A"][i]["I"]+1})
    if "martialProwess" in opponent and opponent["martialProwess"]==True:
        firstRoundOpp.update({"def_ws": firstRoundOpp["def_ws"]+1})
        for i in range(len(firstRoundOpp["A"])):
            firstRoundOpp["A"][i].update({"ws": firstRoundOpp["A"][i]["ws"]+1})
    if "hatred" in opponent:
        for hated in opponent["hatred"]:
            for i in range(len(firstRoundOpp["A"])):
                if "hatred" not in firstRoundOpp["A"][i]:
                    firstRoundOpp["A"][i]["hatred"]=[]
                firstRoundOpp["A"][i]["hatred"].append(hated)

    firstRound=combatRound(firstRoundWolf, firstRoundOpp)
    secondRound=combatRound(secondRoundWolf, secondRoundOpp)
    thirdRound=combatRound(wolf, opponent)

    chanceWolfDeathblow=0
    if "deathblow" in wolf and wolf["deathblow"]==True:
        deathblowAttack=weaponProfile(wolf, "deathblow")
        deathblowAttack.update({'deathblow': True})
        chanceWolfDeathblow=chanceToInjure(deathblowAttack, opponent)
    chanceOppDeathblow=0
    if "deathblow" in opponent and opponent["deathblow"]==True:
        deathblowAttack=weaponProfile(opponent, "deathblow")
        deathblowAttack.update({'deathblow': True})
        chanceOppDeathblow=chanceToInjure(deathblowAttack, wolf)

    chanceWon=firstRound[0]+firstRound[3]*secondRound[0]+firstRound[3]*secondRound[3]*(thirdRound[0]/(1-thirdRound[3]))
    chanceActuallyWon=chanceWon*(1-chanceOppDeathblow)

    chanceLost=firstRound[1]+firstRound[3]*secondRound[1]+firstRound[3]*secondRound[3]*(thirdRound[1]/(1-thirdRound[3]))
    chanceActuallyLost=chanceLost*(1-chanceWolfDeathblow)

    chanceDrawn=firstRound[2]+firstRound[3]*secondRound[2]+firstRound[3]*secondRound[3]*(thirdRound[2]/(1-thirdRound[3]))
    chanceActuallyDrawn=chanceDrawn+chanceWon*chanceOppDeathblow+chanceLost*chanceWolfDeathblow

    return [chanceActuallyWon, chanceActuallyLost, chanceActuallyDrawn]

def splitRoundChances(roundChances, wolfAbility, ability):
    newRoundChances=[]
    for roundChance in roundChances:
        if ability=="netters":
            weakWolf=copy.deepcopy(roundChance[1])
            weakWolf["S"]=weakWolf["S"]-1
            for i,weakWolfA in enumerate(weakWolf["A"]):
                weakWolf["A"][i]["S"]=weakWolf["A"][i]["S"]-1
            weakOpp=copy.deepcopy(roundChance[2])
            weakOpp["S"]=weakOpp["S"]-1
            for i,weakOppA in enumerate(weakOpp["A"]):
                weakOpp["A"][i]["S"]=weakOpp["A"][i]["S"]-1
            
            if wolfAbility==True:
                newRoundChances.append([roundChance[0]/6, weakWolf, roundChance[2]])
                newRoundChances.append([roundChance[0]*5/6, roundChance[1], weakOpp])
            else:
                newRoundChances.append([roundChance[0]*5/6, weakWolf, roundChance[2]])
                newRoundChances.append([roundChance[0]/6, roundChance[1], weakOpp])
        elif ability=="blessingOfChaos":
            if wolfAbility==True:
                wolf_stingingBarbs=copy.deepcopy(roundChance[1])
                for i in range(len(wolf_stingingBarbs["A"])):
                    wolf_stingingBarbs["A"][i].update({"poison": True})
                wolf_scythingTalons=copy.deepcopy(roundChance[1])
                for i in range(len(wolf_stingingBarbs["A"])):
                    wolf_stingingBarbs["A"][i].update({"ap": -2})
                wolf_chitinousHide=copy.deepcopy(roundChance[1])
                wolf_chitinousHide.update({"T": wolf_chitinousHide["T"]+1})

                newRoundChances.append([roundChance[0]/3, wolf_stingingBarbs, roundChance[2]])
                newRoundChances.append([roundChance[0]/3, wolf_scythingTalons, roundChance[2]])
                newRoundChances.append([roundChance[0]/3, wolf_chitinousHide, roundChance[2]])
            else:
                opp_stingingBarbs=copy.deepcopy(roundChance[2])
                for i in range(len(opp_stingingBarbs["A"])):
                    opp_stingingBarbs["A"][i].update({"poison": True})
                opp_scythingTalons=copy.deepcopy(roundChance[2])
                for i in range(len(opp_stingingBarbs["A"])):
                    opp_stingingBarbs["A"][i].update({"ap": -2})
                opp_chitinousHide=copy.deepcopy(roundChance[2])
                opp_chitinousHide.update({"T": opp_chitinousHide["T"]+1})

                newRoundChances.append([roundChance[0]/3, roundChance[1], opp_stingingBarbs])
                newRoundChances.append([roundChance[0]/3, roundChance[1], opp_scythingTalons])
                newRoundChances.append([roundChance[0]/3, roundChance[1], opp_chitinousHide])
        elif ability=="cultHound" or ability=="cultCrow" or ability=="cultSerpent" or ability=="cultRaptor":
            if wolfAbility==True:
                ld=roundChance[1][ability]
            else:
                ld=roundChance[2][ability]
            match ld:
                case 2: 
                    ldChance=1/36
                case 3: 
                    ldChance=3/36
                case 4: 
                    ldChance=6/36
                case 5: 
                    ldChance=10/36
                case 6: 
                    ldChance=15/36
                case 7: 
                    ldChance=21/36
                case 8: 
                    ldChance=26/36
                case 9: 
                    ldChance=30/36
                case 10: 
                    ldChance=33/36
                case 11: 
                    ldChance=35/36
                case 12: 
                    ldChance=36/36
                case _:
                    raise TypeError("invalid cult leadership value")
    
            if wolfAbility==True:
                wolf_cult=copy.deepcopy(roundChance[1])
                wolf_cult.update({ability: True})
                wolf_nocult=copy.deepcopy(roundChance[1])
                wolf_nocult.update({ability: False})
                
                newRoundChances.append([roundChance[0]*ldChance, wolf_cult, roundChance[2]])
                newRoundChances.append([roundChance[0]*(1-ldChance), wolf_nocult, roundChance[2]])
            else:
                opp_cult=copy.deepcopy(roundChance[2])
                opp_cult.update({ability: True})
                opp_nocult=copy.deepcopy(roundChance[2])
                opp_nocult.update({ability: False})
                
                newRoundChances.append([roundChance[0]*ldChance, roundChance[1], opp_cult])
                newRoundChances.append([roundChance[0]*(1-ldChance), roundChance[1], opp_nocult])
        else:
            raise TypeError("invalid per round ability")


    return newRoundChances

def simulateDuel(wolf, opponent):
    roundChances=[[1, wolf, opponent]]
    if "netters" in wolf and wolf["netters"]==True:
        roundChances=splitRoundChances(roundChances, True, "netters")
    if "netters" in opponent and opponent["netters"]==True:
        roundChances=splitRoundChances(roundChances, False, "netters")
    if "blessingOfChaos" in wolf and wolf["blessingOfChaos"]==True:
        roundChances=splitRoundChances(roundChances, True, "blessingOfChaos")
    if "blessingOfChaos" in opponent and opponent["blessingOfChaos"]==True:
        roundChances=splitRoundChances(roundChances, False, "blessingOfChaos")

    if "cultHound" in wolf:
        roundChances=splitRoundChances(roundChances, True, "cultHound")
    if "cultCrow" in wolf:
        roundChances=splitRoundChances(roundChances, True, "cultCrow")
    if "cultSerpent" in wolf:
        roundChances=splitRoundChances(roundChances, True, "cultSerpent")
    if "cultRaptor" in wolf:
        roundChances=splitRoundChances(roundChances, True, "cultRaptor")
    if "cultHound" in opponent:
        roundChances=splitRoundChances(roundChances, False, "cultHound")
    if "cultCrow" in opponent:
        roundChances=splitRoundChances(roundChances, False, "cultCrow")
    if "cultSerpent" in opponent:
        roundChances=splitRoundChances(roundChances, False, "cultSerpent")
    if "cultRaptor" in opponent:
        roundChances=splitRoundChances(roundChances, False, "cultRaptor")

    #I believe it is mathenatically equivelent to calculate the whole duel for each option of netters/blessingOfChaos and average them, but in some cases that may be incorrect
    finalResults=[0, 0, 0]
    for roundChance in roundChances:
        roundResults=simulateDuelInstance(roundChance[1], roundChance[2])
        finalResults[0]=finalResults[0]+roundChance[0]*roundResults[0]
        finalResults[1]=finalResults[1]+roundChance[0]*roundResults[1]
        finalResults[2]=finalResults[2]+roundChance[0]*roundResults[2]
    return finalResults

def weaponProfile(champion, weapon, **kwargs):
    ap=0
    ab=0
    S=champion["S"]
    I=champion["I"]
    strikes=0
    if "strikesFirst" in champion and champion["strikesFirst"]==True:
        strikes=strikes+1
    magical=False
    if "magicAttacks" in champion and champion["magicAttacks"]==True:
        magical=True
    attackSpecialA=[]
    ldFailChance=1
    if weapon=="singleHand":
        if "ensorcelledWeapons" in champion and champion["ensorcelledWeapons"]==True or "khopesh" in champion and champion["khopesh"]==True or "gromrilWeapons" in champion and champion["gromrilWeapons"]==True:
            ap=-1
        if "ensorcelledWeapons" in champion and champion["ensorcelledWeapons"]==True:
            magical=True
        if "ithilmarWeapons" in champion and champion["ithilmarWeapons"]==True:
            attackSpecialA.append("ithilmarWeapons")
    elif weapon=="additionalHand" :
        pass
    elif weapon=="additionalHandFlaming":
        attackSpecialA.append("flaming")
    elif weapon=="halberd":
        S=S+1
        ap=-1
        ab=1
    elif weapon=="flail":
        ap=-2
    elif weapon=="great":
        S=S+2
        ap=-2
        ab=1
        strikes=strikes-1
    elif weapon=="stomp":
        I=0
        attackSpecialA.append("stomp")
    elif weapon=="hugeGob":
        ap=-1
        ab=1
    elif weapon=="greatHammer":
        S=S+2
        ap=-2
        ab=2
        magical=True
    elif weapon=="steamDrill":
        S=S+3
        ap=-3
        strikes=strikes-1
    elif weapon=="gromrilGreatAxe":
        S=S+2
        ap=-3
        strikes=strikes-1
    elif weapon=="deathblow":
        S=3
        ap=-1
        I=0
    elif weapon=="wolfHammer":
        S=S+1
        ap=-2
    elif weapon=="ceremonialHalberd":
        S=S+1
        ap=-1
        ab=1
        magical=True
    elif weapon=="hoethSword":
        S=S+2
        ap=-2
        magical=True
    elif weapon=="chracianGreatBlade":
        S=S+2
        ap=-2
        strikes=strikes-1
    elif weapon=="polearm":
        S=S+1
        ap=-1
    elif weapon=="asraiSpear":
        ap=-1
    elif weapon=="rangerGlaive":
        S=S+2
        ap=-2
    elif weapon=="cathayanLance":
        ab=1
    else:
        raise TypeError("interal error, invalid weapon")
          
    #NOTE: ab not for magic weapons
    if "bigUns" in champion and champion["bigUns"]==True:
        S=S+1
        ab=ab+1

    #NOTE: def_ws and leadership already calculated into profile
    if "sonsOfGhorros" in champion and champion["sonsOfGhorros"]==True:
        ab=ab+1

    #NOTE: only applies to one nonmagical weapon
    if "kinbandTorgovann" in champion and champion["kinbandTorgovann"]==True:
        ap=ap-1

    if "whirlingDeath" in champion and champion["whirlingDeath"]==True:
        ap=ap-2

    if "armourBane" in champion and champion["armourBane"]==True:
        ab=ab+champion["armourBane"]

    if I!=0:
        if strikes>0:
            I=10
        elif strikes<0:
            I=1

    if 'psychImmune' in champion and champion['psychImmune']==True or 'fear' in champion and champion['fear']==True or 'psychImmune' in kwargs and kwargs.get('psychImmune')==True or 'fear' in kwargs and kwargs.get('fear')==True:
        ldFailChance=0
    else:
        if 'ld' in kwargs:
            ld=kwargs.get('ld')
        else:
            ld=champion['ld']
        match ld:
            case 12: 
                ldFailChance=0/36
            case 11: 
                ldFailChance=1/36
            case 10: 
                ldFailChance=3/36
            case 9: 
                ldFailChance=6/36
            case 8: 
                ldFailChance=10/36
            case 7: 
                ldFailChance=15/36
            case 6: 
                ldFailChance=21/36
            case 5: 
                ldFailChance=26/36
            case 4: 
                ldFailChance=30/36
            case 3: 
                ldFailChance=33/36
            case 2: 
                ldFailChance=35/36
            case _:
                raise TypeError("invalid leadership value")
        if 'veteran' in champion and champion['veteran']==True or 'markOfChaosUndivided' in champion and champion['markOfChaosUndivided']==True or 'questingVow' in champion and champion['questingVow']==True or 'veteran' in kwargs and kwargs.get('veteran')==True or 'markOfChaosUndivided' in kwargs and kwargs.get('markOfChaosUndivided')==True or 'questingVow' in kwargs and kwargs.get('questingVow')==True:
            ldFailChance=ldFailChance*ldFailChance
    

    profile={'ws': champion["def_ws"], 'S': S, 'I': I, 'ap': ap, 'armourBane': ab, 'magical': magical, 'ldFailChance': ldFailChance}
    if "specialA" in champion:
        for spec in champion["specialA"]:
            profile[spec]=True
    for spec in attackSpecialA:
        profile[spec]=True

    if 'randomAttacks' in kwargs:
        profile['randomAttacks']=kwargs.get('randomAttacks')

    if "primalFury" in champion:
        profile["primalFury"]=champion["primalFury"]
    
    return profile



#tomb kings
skeletalSteed={'specialA': ['mount'], 'def_ws': 2, 'S': 3, 'I': 2, 'psychImmune': True}

#skeleton archer
champ={'def_ws': 2, 'S': 3, 'I': 2, 'T': 3, 'armour': 6, 'regen': 6, 'undead': True, 'A': [], 'psychImmune': True, 'fear': True}
champ["A"].append(weaponProfile(champ, "singleHand"))
masterOfArrows_skeletonArcher=champ

#skeleton horse archer
champ=copy.deepcopy(masterOfArrows_skeletonArcher)
champ["A"].append(weaponProfile(skeletalSteed, "singleHand"))
masterOfHorse_skeletonHorseArcher=champ

#skeleton warriors (parry)
champ=copy.deepcopy(masterOfArrows_skeletonArcher)
champ.update({"armour": 4})
champ["A"].append(weaponProfile(champ, "singleHand"))
masterOfArms_skeletonWarrior=champ

#seleton infantry cohort, no magic items
champ=copy.deepcopy(masterOfArms_skeletonWarrior)
for i in range(len(champ["A"])):
    champ["A"][i]["I"]=3
masterOfArms_skeletonInfantryCohort=champ

#skeleton horsemen
champ=copy.deepcopy(masterOfArms_skeletonWarrior)
champ.update({"armour": 5})
champ["A"].append(weaponProfile(skeletalSteed, "singleHand"))
masterOfHorse_skeletonHorseman=champ

#skeleton cavalry cohort, no magic items
champ=copy.deepcopy(masterOfArms_skeletonInfantryCohort)
champ.update({"armour": 5})
champ["A"].append(weaponProfile(skeletalSteed, "singleHand"))
masterOfHorse_skeltonCavalryCohort=champ

#tomb guard with shield (parry), no magic items
champ={'def_ws': 3, 'S': 4, 'I': 3, 'T': 4, 'armour': 4, 'regen': 6, 'khopesh': True, 'specialA': ["cleavingBlow"], 'undead': True, 'A': [], 'psychImmune': True, 'fear': True}
champ["A"].append(weaponProfile(champ, "singleHand"))
tombCaptain_tombGuard_shield=champ

#tomb guard with halberd, no magic items
champ={'def_ws': 3, 'S': 4, 'I': 3, 'T': 4, 'armour': 6, 'regen': 6, 'khopesh': True, 'specialA': ["cleavingBlow"], 'undead': True, 'A': [], 'psychImmune': True, 'fear': True}
champ["A"].append(weaponProfile(champ, "halberd"))
tombCaptain_tombGuard_halberd=champ

tombKingChampions=['masterOfArrows_skeletonArcher', 'masterOfHorse_skeletonHorseArcher', 'masterOfArms_skeletonWarrior', 'masterOfArms_skeletonInfantryCohort', 'masterOfHorse_skeletonHorseman', 'masterOfHorse_skeltonCavalryCohort', 'tombCaptain_tombGuard_shield', 'tombCaptain_tombGuard_halberd']


#greenskins, ignoring fear of elves
giantWolf={'specialA': ['mount'], 'def_ws': 3, 'S': 3, 'I': 3}
giantSpider={'specialA': ['mount'], 'def_ws': 3, 'S': 3, 'I': 4, 'orcsGoblins': True, 'specialA': ["poison"]}
boar={'specialA': ['mount'], 'def_ws': 3, 'S': 3, 'I': 3}
bounderSquig={'specialA': ['mount'], 'def_ws': 4, 'S': 5, 'I': 4}

#goblin mob (parry)
champ={'def_ws': 2, 'S': 3, 'I': 3, 'T': 3, 'armour': 4, 'orcsGoblins': True, 'A': [], 'ld': 9}
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
boss_goblinMob=champ

#night goblin mob (parry) (treating netters as working because it only makes sense for things like primal fury to work in the challenge)
champ={'def_ws': 2, 'S': 3, 'I': 3, 'T': 3, 'armour': 5, 'netters': True, 'orcsGoblins': True, 'A': [], 'ld': 8}
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
boss_nightGoblinMob=champ

#orc boss with shield (parry), light armour, and big uns
champ={'def_ws': 3, 'S': 3, 'I': 3, 'T': 4, 'armour': 4, 'bigUns': True, 'orcsGoblins': True, 'A': [], 'ld': 9}
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
boss_orcMob_shieldArmour=champ

#orc boss with shield (parry), warpaint, and big uns
champ=copy.deepcopy(boss_orcMob_shieldArmour)
champ.update({"armour": 5})
champ.update({"ward": 6})
boss_orcMob_shieldWarpaint=champ

#orc boss with two hand weapons, light armour, and big uns
champ=copy.deepcopy(boss_orcMob_shieldArmour)
champ.update({"armour": 6})
champ["A"].append(weaponProfile(champ, "singleHand"))
boss_orcMob_armour=champ

#orc boss with two hand weapons, warpaint, and big uns
champ=copy.deepcopy(boss_orcMob_shieldWarpaint)
champ.update({"armour": 7})
champ["A"].append(weaponProfile(champ, "singleHand"))
boss_orcMob_warpaint=champ

#goblin wolf rider with shield and light armour
champ=copy.deepcopy(boss_goblinMob)
champ.update({"ld": 7})
champ.update({"armour": 5})
champ["A"].append(weaponProfile(giantWolf, "singleHand", ld=champ['ld']))
boss_goblinWolfRider=champ

#goblin spider rider with shiled and light armour
champ=copy.deepcopy(boss_goblinMob)
champ.update({"ld": 7})
champ.update({"armour": 5})
for i in range(len(champ["A"])):
    champ["A"][i].update({"poison": True})
champ["A"].append(weaponProfile(giantSpider, "singleHand", ld=champ['ld']))
boss_goblinSpiderRider=champ

#black orc with shield (parry)
champ={'def_ws': 4, 'S': 4, 'I': 3, 'T': 4, 'armour': 3, 'orcsGoblins': True, 'A': [], 'ld': 8, 'veteran': True}
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
boss_blackOrcMob_shield=champ

#black orc with additional hand weapon
champ=copy.deepcopy(boss_blackOrcMob_shield)
champ.update({"armour": 4})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "additionalHand"))
champ["A"].append(weaponProfile(champ, "additionalHand"))
champ["A"].append(weaponProfile(champ, "additionalHand"))
boss_blackOrcMob_extraHand=champ

#black orc with great weapon
champ=copy.deepcopy(boss_blackOrcMob_extraHand)
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "great"))
champ["A"].append(weaponProfile(champ, "great"))
boss_blackOrcMob_great=champ

#boar boy with heavy armour, shield (parry), and big uns
champ=copy.deepcopy(boss_orcMob_shieldArmour)
champ.update({"armour": 2})
champ["A"].append(weaponProfile(boar, "singleHand", ld=champ['ld']))
boss_boarBoy_armour=champ

#boar boy with warpaint, shield (parry), and big uns
champ=copy.deepcopy(boss_orcMob_shieldWarpaint)
champ.update({"armour": 4})
champ["A"].append(weaponProfile(boar, "singleHand", ld=champ['ld']))
boss_boarBoy_warpaint=champ

#squig hopper with light armour
champ=copy.deepcopy(boss_nightGoblinMob)
champ.update({"armour": 6})
champ["A"].append(weaponProfile(bounderSquig, "hugeGob", ld=champ['ld']))
champ["A"].append(weaponProfile(bounderSquig, "hugeGob", ld=champ['ld']))
boss_squigHopper=champ

greenskinChampions=['boss_goblinMob', 'boss_nightGoblinMob', 'boss_orcMob_shieldArmour', 'boss_orcMob_shieldWarpaint', 'boss_orcMob_armour', 'boss_orcMob_warpaint', 'boss_goblinWolfRider', 'boss_goblinSpiderRider', 'boss_blackOrcMob_shield', 'boss_blackOrcMob_extraHand', 'boss_blackOrcMob_great', 'boss_boarBoy_armour', 'boss_boarBoy_warpaint', 'boss_squigHopper']


#beastmen

#bestigor with max warband leadership using hand weapon
champ={'def_ws': 4, 'S': 4, 'I': 4, 'T': 4, 'armour': 5, 'primalFury': 10, 'beastmen': True, 'A': [], 'ld': 10, 'markOfChaosUndivided': True}
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
gourgeHorn_singleHand=champ

#bestigor with max warband leadership using great weapon
champ=copy.deepcopy(gourgeHorn_singleHand)
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "great"))
champ["A"].append(weaponProfile(champ, "great"))
gourgeHorn_great=champ

#gor with max warband leadership using hand weapon and shield (parry)
champ={'def_ws': 4, 'S': 3, 'I': 3, 'T': 4, 'armour': 5, 'primalFury': 10, 'beastmen': True, 'A': [], 'ld': 10, 'markOfChaosUndivided': True}
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
trueHorn_shield=champ

#gor with max warband leadership using extra hand weapon
champ=copy.deepcopy(trueHorn_shield)
champ.update({"armour": 7})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "additionalHand"))
champ["A"].append(weaponProfile(champ, "additionalHand"))
champ["A"].append(weaponProfile(champ, "additionalHand"))
trueHorn_extraHand=champ

#gor with max warband leadership using great weapon
champ=copy.deepcopy(trueHorn_extraHand)
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "great"))
champ["A"].append(weaponProfile(champ, "great"))
trueHorn_great=champ

#ungor with max warband leadership (parry)
champ={'def_ws': 3, 'S': 3, 'I': 3, 'T': 3, 'armour': 5, 'primalFury': 9, 'beastmen': True, 'A': [], 'ld': 9, 'markOfChaosUndivided': True}
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
halfHorn=champ

#centigor with max warband leadership and sons of ghorros (already in def_ws and leadership) using hand weapon and shield (parry)
champ={'def_ws': 5, 'S': 4, 'I': 2, 'T': 4, 'armour': 5, 'sonsOfGhorros': True, 'primalFury': 10, 'beastmen': True, 'A': [], 'ld': 10, 'markOfChaosUndivided': True}
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "stomp"))
gorehoof_shield=champ

#centigor with max warband leadership and sons of ghorros (already in def_ws and leadership) using great weapon
champ=copy.deepcopy(gorehoof_shield)
champ.update({"armour": 7})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "great"))
champ["A"].append(weaponProfile(champ, "great"))
champ["A"].append(weaponProfile(champ, "stomp"))
gorehoof_great=champ

#warped gor with max warband leadership using hand weapon and shield (parry)
champ={'def_ws': 4, 'S': 3, 'I': 3, 'T': 4, 'armour': 4, 'primalFury': 10, 'blessingOfChaos': True, 'beastmen': True, 'A': [], 'ld': 10, 'markOfChaosUndivided': True}
champ["A"].append(weaponProfile(champ, "singleHand", randomAttacks=[1, 2, 3]))
spliceHorn_shield=champ

#warped gor with max warband leadership using extra hand weapon
champ=copy.deepcopy(spliceHorn_shield)
champ.update({"armour": 7})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "additionalHand", randomAttacks=[1, 2, 3]))
champ["A"].append(weaponProfile(champ, "additionalHand"))
spliceHorn_extraHand=champ

beastmenChampions=['gourgeHorn_singleHand', 'gourgeHorn_great', 'trueHorn_shield', 'trueHorn_extraHand', 'trueHorn_great', 'halfHorn', 'gorehoof_shield', 'gorehoof_great', 'spliceHorn_shield', 'spliceHorn_extraHand']


#warriors of chaos (excluding chaotic traits similarly to magic weapons, but including cults as being used on the first round of the challenge, though i'm not sure if "fight as if engaged in a challenge" involves command phases or if it is even a good idea)
chaosSteed={'specialA': ['mount'], 'def_ws': 3, 'S': 4, 'I': 3}
warhorse={'specialA': ['mount'], 'def_ws': 3, 'S': 3, 'I': 3}

#chaos knight of nurgle
champ={'def_ws': 5, 'S': 4, 'I': 4, 'T': 4, 'markOfNurgle': True, 'ensorcelledWeapons': True, 'armour': 3, 'ward': 6, 'chaosWarriors': True, 'A': [], 'ld': 8}
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(chaosSteed, "singleHand", ld=champ['ld']))
champion_chaosKnight_nurgle=champ

#chaos knight of slaanesh
champ=copy.deepcopy(champion_chaosKnight_nurgle)
champ.update({'markOfNurgle': False})
champ.update({'markOfSlaanesh': True})
champion_chaosKnight_slaanesh=champ

#undivided chaos knight
champ=copy.deepcopy(champion_chaosKnight_nurgle)
champ.update({'markOfNurgle': False})
champ.update({'markOfChaosUndivided': True})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(chaosSteed, "singleHand", ld=champ['ld'], markOfChaosUndivided=True))
champion_chaosKnight_undivided=champ

#chaos warrior of nurgle with shield (parry)
champ={'def_ws': 5, 'S': 4, 'I': 4, 'T': 4, 'markOfNurgle': True, 'ensorcelledWeapons': True, 'armour': 3, 'ward': 6, 'chaosWarriors': True, 'A': [], 'ld': 8}
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
champion_chaosWarrior_shield_nurgle=champ

#chaos warrior of slaanesh with shield (parry)
champ=copy.deepcopy(champion_chaosWarrior_shield_nurgle)
champ.update({'markOfNurgle': False})
champ.update({'markOfSlaanesh': True})
champion_chaosWarrior_shield_slaanesh=champ

#undivided chaos warriors with shield (parry)
champ=copy.deepcopy(champion_chaosWarrior_shield_nurgle)
champ.update({'markOfNurgle': False})
champ.update({'markOfChaosUndivided': True})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
champion_chaosWarrior_shield_undivided=champ

#chaos warrior of nurgle with extra hand weapon 
champ=copy.deepcopy(champion_chaosWarrior_shield_nurgle)
champ.update({"armour": 5})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "additionalHand"))
champ["A"].append(weaponProfile(champ, "additionalHand"))
champ["A"].append(weaponProfile(champ, "additionalHand"))
champion_chaosWarrior_extraHand_nurgle=champ

#chaos warrior of slaanesh with extra hand weapon
champ=copy.deepcopy(champion_chaosWarrior_extraHand_nurgle)
champ.update({'markOfNurgle': False})
champ.update({'markOfSlaanesh': True})
champion_chaosWarrior_extraHand_slaanesh=champ

#undivided chaos warriors with extra hand weapon
champ=copy.deepcopy(champion_chaosWarrior_extraHand_nurgle)
champ.update({'markOfNurgle': False})
champ.update({'markOfChaosUndivided': True})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "additionalHand"))
champ["A"].append(weaponProfile(champ, "additionalHand"))
champ["A"].append(weaponProfile(champ, "additionalHand"))
champion_chaosWarrior_extraHand_undivided=champ

#chaos warrior of nurgle with great weapon
champ=copy.deepcopy(champion_chaosWarrior_extraHand_nurgle)
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "great"))
champ["A"].append(weaponProfile(champ, "great"))
champion_chaosWarrior_great_nurgle=champ

#chaos warrior of slaanesh with great weapon
champ=copy.deepcopy(champion_chaosWarrior_great_nurgle)
champ.update({'markOfNurgle': False})
champ.update({'markOfSlaanesh': True})
champion_chaosWarrior_great_slaanesh=champ

#undivided chaos warriors with great weapon
champ=copy.deepcopy(champion_chaosWarrior_great_nurgle)
champ.update({'markOfNurgle': False})
champ.update({'markOfChaosUndivided': True})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "great"))
champ["A"].append(weaponProfile(champ, "great"))
champion_chaosWarrior_great_undivided=champ

#chaos warrior of nurgle with halberd
champ=copy.deepcopy(champion_chaosWarrior_extraHand_nurgle)
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "halberd"))
champ["A"].append(weaponProfile(champ, "halberd"))
champion_chaosWarrior_halberd_nurgle=champ

#chaos warrior of slaanesh with halberd
champ=copy.deepcopy(champion_chaosWarrior_halberd_nurgle)
champ.update({'markOfNurgle': False})
champ.update({'markOfSlaanesh': True})
champion_chaosWarrior_halberd_slaanesh=champ

#undivided chaos warriors with halberd
champ=copy.deepcopy(champion_chaosWarrior_halberd_nurgle)
champ.update({'markOfNurgle': False})
champ.update({'markOfChaosUndivided': True})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "halberd"))
champ["A"].append(weaponProfile(champ, "halberd"))
champion_chaosWarrior_halberd_undivided=champ

#bloody hound marauders using shield (parry) with maximum rank bonus
champ={'def_ws': 4, 'S': 3, 'I': 3, 'T': 3, 'cultHound': 10, 'armour': 4, 'chaosWarriors': True, 'A': [], 'ld': 10}
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
headman_marauder_shield_hound=champ

#carrion crow marauders using shield (parry) with maximum rank bonus
champ=copy.deepcopy(headman_marauder_shield_hound)
champ.update({'cultCrow': champ['cultHound']})
del champ['cultHound']
headman_marauder_shield_crow=champ

#slithering serpent marauders using shield (parry) with maximum rank bonus
champ=copy.deepcopy(headman_marauder_shield_hound)
champ.update({'cultSerpent': champ['cultHound']})
del champ['cultHound']
headman_marauder_shield_serpent=champ

#fell raptor marauders using shield (parry) with maximum rank bonus
champ=copy.deepcopy(headman_marauder_shield_hound)
champ.update({'cultRaptor': champ['cultHound']})
del champ['cultHound']
headman_marauder_shield_raptor=champ

#bloody hound marauder horsemen using shield with maximum (1) rank bonus
champ=copy.deepcopy(headman_marauder_shield_hound)
champ.update({'ld': 8})
champ.update({'armour': 5})
champ.update({'cultHound': 8})
champ["A"].append(weaponProfile(warhorse, "singleHand", ld=champ['ld']))
horsemaster_marauder_shield_hound=champ

#carrion crow marauder horsemen using shield with maximum (1) rank bonus
champ=copy.deepcopy(horsemaster_marauder_shield_hound)
champ.update({'cultCrow': champ['cultHound']})
del champ['cultHound']
horsemaster_marauder_shield_crow=champ

#slithering serpent marauder horsemen using shield with maximum (1) rank bonus
champ=copy.deepcopy(horsemaster_marauder_shield_hound)
champ.update({'cultSerpent': champ['cultHound']})
del champ['cultHound']
horsemaster_marauder_shield_serpent=champ

#fell raptor marauder horsemen using shield with maximum (1) rank bonus
champ=copy.deepcopy(horsemaster_marauder_shield_hound)
champ.update({'cultRaptor': champ['cultHound']})
del champ['cultHound']
horsemaster_marauder_shield_raptor=champ

#bloody hound marauders using flail with maximum rank bonus
champ=copy.deepcopy(headman_marauder_shield_hound)
champ.update({'armour': 6})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "flail"))
champ["A"].append(weaponProfile(champ, "flail"))
headman_marauder_flail_hound=champ

#carrion crow marauders using flail with maximum rank bonus
champ=copy.deepcopy(headman_marauder_flail_hound)
champ.update({'cultCrow': champ['cultHound']})
del champ['cultHound']
headman_marauder_flail_crow=champ

#slithering serpent marauders using flail with maximum rank bonus
champ=copy.deepcopy(headman_marauder_flail_hound)
champ.update({'cultSerpent': champ['cultHound']})
del champ['cultHound']
headman_marauder_flail_serpent=champ

#fell raptor marauders using flail with maximum rank bonus
champ=copy.deepcopy(headman_marauder_flail_hound)
champ.update({'cultRaptor': champ['cultHound']})
del champ['cultHound']
headman_marauder_flail_raptor=champ

#bloody hound marauder horsemen using flail with maximum (1) rank bonus
champ=copy.deepcopy(headman_marauder_flail_hound)
champ.update({'cultHound': 8})
champ["A"].append(weaponProfile(warhorse, "singleHand", ld=champ['ld']))
horsemaster_marauder_flail_hound=champ

#carrion crow marauder horsemen using flail with maximum (1) rank bonus
champ=copy.deepcopy(horsemaster_marauder_flail_hound)
champ.update({'cultCrow': champ['cultHound']})
del champ['cultHound']
horsemaster_marauder_flail_crow=champ

#slithering serpent marauder horsemen using flail with maximum (1) rank bonus
champ=copy.deepcopy(horsemaster_marauder_flail_hound)
champ.update({'cultSerpent': champ['cultHound']})
del champ['cultHound']
horsemaster_marauder_flail_serpent=champ

#fell raptor marauder horsemen using flail with maximum (1) rank bonus
champ=copy.deepcopy(horsemaster_marauder_flail_hound)
champ.update({'cultRaptor': champ['cultHound']})
del champ['cultHound']
horsemaster_marauder_flail_raptor=champ

#bloody hound marauders using great weapons with maximum rank bonus
champ=copy.deepcopy(headman_marauder_flail_hound)
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "great"))
champ["A"].append(weaponProfile(champ, "great"))
headman_marauder_great_hound=champ

#carrion crow marauders using great weapons with maximum rank bonus
champ=copy.deepcopy(headman_marauder_great_hound)
champ.update({'cultCrow': champ['cultHound']})
del champ['cultHound']
headman_marauder_great_crow=champ

#slithering serpent marauders using great weapons with maximum rank bonus
champ=copy.deepcopy(headman_marauder_great_hound)
champ.update({'cultSerpent': champ['cultHound']})
del champ['cultHound']
headman_marauder_great_serpent=champ

#fell raptor marauders using great weapons with maximum rank bonus
champ=copy.deepcopy(headman_marauder_great_hound)
champ.update({'cultRaptor': champ['cultHound']})
del champ['cultHound']
headman_marauder_great_raptor=champ

#chosen chaos warriors of nurgle using shield (parry)
champ={'def_ws': 5, 'S': 4, 'I': 4, 'T': 4, 'markOfNurgle': True, 'ensorcelledWeapons': True, 'armour': 3, 'ward': 6, 'chaosWarriors': True, 'A': [], 'ld': 9}
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
champion_chosenWarrior_shield_nurgle=champ

#chosen chaos warriors of slaanesh using shield (parry)
champ=copy.deepcopy(champion_chosenWarrior_shield_nurgle)
champ.update({'markOfNurgle': False})
champ.update({'markOfSlaanesh': True})
champion_chosenWarrior_shield_slaanesh=champ

#undivided chosen chaos warriors using shield (parry)
champ=copy.deepcopy(champion_chosenWarrior_shield_nurgle)
champ.update({'markOfNurgle': False})
champ.update({'markOfChaosUndivided': True})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
champion_chosenWarrior_shield_undivided=champ

#chosen chaos knights of nurgle (with barding instead of parry)
champ=copy.deepcopy(champion_chosenWarrior_shield_nurgle)
champ["A"].append(weaponProfile(chaosSteed, "singleHand", ld=champ['ld']))
champion_chosenKnight_nurgle=champ

#chosen chaos knights of slaanesh (with barding instead of parry)
champ=copy.deepcopy(champion_chosenKnight_nurgle)
champ.update({'markOfNurgle': False})
champ.update({'markOfSlaanesh': True})
champion_chosenKnight_slaanesh=champ

#undivided chosen chaos knights (with barding instead of parry)
champ=copy.deepcopy(champion_chosenKnight_nurgle)
champ.update({'markOfNurgle': False})
champ.update({'markOfChaosUndivided': True})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(chaosSteed, "singleHand", ld=champ['ld'], markOfChaosUndivided=True))
champion_chosenWarrior_shield_undivided=champ
champion_chosenKnight_undivided=champ

#chosen chaos warriors of nurgle with additional hand weapon
champ=copy.deepcopy(champion_chosenWarrior_shield_nurgle)
champ.update({'armour': 4})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "additionalHand"))
champ["A"].append(weaponProfile(champ, "additionalHand"))
champ["A"].append(weaponProfile(champ, "additionalHand"))
champ["A"].append(weaponProfile(champ, "additionalHand"))
champion_chosenWarrior_extraHand_nurgle=champ

#chosen chaos warriors of slaanesh with additional hand weapon
champ=copy.deepcopy(champion_chosenWarrior_extraHand_nurgle)
champ.update({'markOfNurgle': False})
champ.update({'markOfSlaanesh': True})
champion_chosenWarrior_extraHand_slaanesh=champ

#undivided chosen chaos warriors with additional hand weapon
champ=copy.deepcopy(champion_chaosWarrior_extraHand_nurgle)
champ.update({'markOfNurgle': False})
champ.update({'markOfChaosUndivided': True})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "additionalHand"))
champ["A"].append(weaponProfile(champ, "additionalHand"))
champ["A"].append(weaponProfile(champ, "additionalHand"))
champ["A"].append(weaponProfile(champ, "additionalHand"))
champion_chosenWarrior_extraHand_undivided=champ

#chosen chaos warriors of nurgle with great weapon
champ=copy.deepcopy(champion_chosenWarrior_extraHand_nurgle)
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "great"))
champ["A"].append(weaponProfile(champ, "great"))
champ["A"].append(weaponProfile(champ, "great"))
champion_chosenWarrior_great_nurgle=champ

#chosen chaos warriors of slaanesh with great weapon
champ=copy.deepcopy(champion_chosenWarrior_great_nurgle)
champ.update({'markOfNurgle': False})
champ.update({'markOfSlaanesh': True})
champion_chosenWarrior_great_slaanesh=champ

#undivided chosen chaos warriors with great weapon
champ=copy.deepcopy(champion_chosenWarrior_great_nurgle)
champ.update({'markOfNurgle': False})
champ.update({'markOfChaosUndivided': True})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "great"))
champ["A"].append(weaponProfile(champ, "great"))
champ["A"].append(weaponProfile(champ, "great"))
champion_chosenWarrior_great_undivided=champ

#chosen chaos warriors of nurgle with halberd
champ=copy.deepcopy(champion_chosenWarrior_extraHand_nurgle)
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "halberd"))
champ["A"].append(weaponProfile(champ, "halberd"))
champ["A"].append(weaponProfile(champ, "halberd"))
champion_chosenWarrior_halberd_nurgle=champ

#chosen chaos warriors of slaanesh with halberd
champ=copy.deepcopy(champion_chosenWarrior_halberd_nurgle)
champ.update({'markOfNurgle': False})
champ.update({'markOfSlaanesh': True})
champion_chosenWarrior_halberd_slaanesh=champ

#undivided chosen chaos warriors with halberd
champ=copy.deepcopy(champion_chosenWarrior_halberd_nurgle)
champ.update({'markOfNurgle': False})
champ.update({'markOfChaosUndivided': True})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "halberd"))
champ["A"].append(weaponProfile(champ, "halberd"))
champ["A"].append(weaponProfile(champ, "halberd"))
champion_chosenWarrior_halberd_undivided=champ

#chaos cultist
champ={'def_ws': 3, 'S': 3, 'I': 3, 'T': 3, 'chaosWarriors': True, 'A': [], 'ld': 9, 'markOfChaosUndivided': True}
champ["A"].append(weaponProfile(champ, "additionalHand"))
champ["A"].append(weaponProfile(champ, "additionalHand"))
champ["A"].append(weaponProfile(champ, "additionalHand"))
apostle_cultist=champ

#marauder berserker using additional hand weapon
champ={'def_ws': 4, 'S': 3, 'I': 3, 'T': 4, 'chaosWarriors': True, 'armour': 6, 'conditionalWards': {'nonmagical': 6}, 'A': [], 'ld': 10, 'markOfChaosUndivided': True}
champ["A"].append(weaponProfile(champ, "additionalHand"))
champ["A"].append(weaponProfile(champ, "additionalHand"))
champ["A"].append(weaponProfile(champ, "additionalHand"))
headtaker_berserker_extraHand=champ

#marauder berserker using flail
champ=copy.deepcopy(headtaker_berserker_extraHand)
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "flail"))
champ["A"].append(weaponProfile(champ, "flail"))
headtaker_berserker_flail=champ

#undivided marauder huscarl using hand weapon and shield
champ={'def_ws': 4, 'S': 3, 'I': 3, 'T': 4, 'chaosWarriors': True, 'armour': 4, 'A': [], 'ld': 9, 'markOfChaosUndivided': True}
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(warhorse, "singleHand", ld=champ['ld']))
firstSword_huscarl_shield_undivided=champ

#nurgle marauder huscarl using hand weapon and shield
champ=copy.deepcopy(firstSword_huscarl_shield_undivided)
champ.update({'markOfChaosUndivided': False})
champ.update({'markOfNurgle': True})
firstSword_huscarl_shield_nurgle=champ

#slaanesh marauder huscarl using hand weapon and shield
champ=copy.deepcopy(firstSword_huscarl_shield_undivided)
champ.update({'markOfChaosUndivided': False})
champ.update({'markOfSlaanesh': True})
firstSword_huscarl_sheild_slaanesh=champ

#undivided marauder huscarl using flail
champ=copy.deepcopy(firstSword_huscarl_shield_undivided)
champ.update({'armour': 5})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "flail"))
champ["A"].append(weaponProfile(champ, "flail"))
champ["A"].append(weaponProfile(warhorse, "singleHand", ld=champ['ld']))
firstSword_huscarl_flail_undivided=champ

#nurgle marauder huscarl using flail
champ=copy.deepcopy(firstSword_huscarl_flail_undivided)
champ.update({'markOfChaosUndivided': False})
champ.update({'markOfNurgle': True})
firstSword_huscarl_flail_nurgle=champ

#slaanesh marauder huscarl using flail
champ=copy.deepcopy(firstSword_huscarl_flail_undivided)
champ.update({'markOfChaosUndivided': False})
champ.update({'markOfSlaanesh': True})
firstSword_huscarl_flail_slaanesh=champ

warriorsOfChaosChampions=['champion_chaosKnight_nurgle', 'champion_chaosKnight_slaanesh', 'champion_chaosWarrior_shield_nurgle', 'champion_chaosWarrior_shield_slaanesh', 'champion_chaosWarrior_extraHand_nurgle', 'champion_chaosWarrior_extraHand_slaanesh', 'champion_chaosWarrior_great_nurgle', 'champion_chaosWarrior_great_slaanesh', 'champion_chaosWarrior_halberd_nurgle', 'champion_chaosWarrior_halberd_slaanesh', 'headman_marauder_shield_hound', 'headman_marauder_shield_crow', 'headman_marauder_shield_serpent', 'headman_marauder_shield_raptor', 'horsemaster_marauder_shield_hound', 'horsemaster_marauder_shield_crow', 'horsemaster_marauder_shield_serpent', 'horsemaster_marauder_shield_raptor', 'headman_marauder_flail_hound', 'headman_marauder_flail_crow', 'headman_marauder_flail_serpent', 'headman_marauder_flail_raptor', 'horsemaster_marauder_flail_hound', 'horsemaster_marauder_flail_crow', 'horsemaster_marauder_flail_serpent', 'horsemaster_marauder_flail_raptor', 'headman_marauder_great_hound', 'headman_marauder_great_crow', 'headman_marauder_great_serpent', 'headman_marauder_great_raptor', 'champion_chosenWarrior_shield_nurgle', 'champion_chosenWarrior_shield_slaanesh', 'champion_chosenKnight_nurgle', 'champion_chosenKnight_slaanesh', 'champion_chosenWarrior_extraHand_nurgle', 'champion_chosenWarrior_extraHand_slaanesh', 'champion_chosenWarrior_great_nurgle', 'champion_chosenWarrior_great_slaanesh', 'champion_chosenWarrior_halberd_nurgle', 'champion_chosenWarrior_halberd_slaanesh', 'apostle_cultist', 'champion_chaosWarrior_shield_undivided', 'champion_chaosWarrior_extraHand_undivided', 'champion_chaosWarrior_great_undivided', 'champion_chaosWarrior_halberd_undivided', 'champion_chosenWarrior_shield_undivided', 'champion_chosenWarrior_extraHand_undivided', 'champion_chosenWarrior_great_undivided', 'champion_chosenWarrior_halberd_undivided', 'champion_chosenKnight_undivided', 'champion_chaosKnight_undivided', 'headtaker_berserker_extraHand', 'headtaker_berserker_flail', 'firstSword_huscarl_shield_undivided', 'firstSword_huscarl_shield_nurgle', 'firstSword_huscarl_sheild_slaanesh', 'firstSword_huscarl_flail_undivided', 'firstSword_huscarl_flail_nurgle', 'firstSword_huscarl_flail_slaanesh']


#dwarves (excluding runes, they are just magic items for dwarves)

#longbeard using sheild (parry)
champ={'def_ws': 5, 'S': 4, 'I': 2, 'T': 4, 'armour': 3, 'gromrilWeapons': True, 'hatred': ['orcsGoblins'], 'A': [], 'ld': 9, 'veteran': True}
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
elder_longbeard_shield=champ

#longbeard using great weapon
champ=copy.deepcopy(elder_longbeard_shield)
champ.update({'armour': 5})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "great"))
champ["A"].append(weaponProfile(champ, "great"))
elder_longbeard_great=champ

#warrior using sheild (parry)
champ={'def_ws': 4, 'S': 3, 'I': 2, 'T': 4, 'armour': 3, 'hatred': ['orcsGoblins'], 'A': [], 'ld': 9, 'veteran': True}
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
veteran_warriors_shield=champ

#warrior using great weapon
champ=copy.deepcopy(veteran_warriors_shield)
champ.update({'armour': 5})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "great"))
champ["A"].append(weaponProfile(champ, "great"))
veteran_warriors_great=champ

#ranger using sheild (parry)
champ={'def_ws': 4, 'S': 3, 'I': 2, 'T': 4, 'armour': 3, 'hatred': ['orcsGoblins'], 'A': [], 'ld': 9}
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
deadeye_rangers_shield=champ

#ranger using great weapon
champ=copy.deepcopy(deadeye_rangers_shield)
champ.update({'armour': 5})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "great"))
champ["A"].append(weaponProfile(champ, "great"))
deadeye_rangers_great=champ

#ranger using brace of pistols
champ=copy.deepcopy(deadeye_rangers_great)
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "additionalHand"))
champ["A"].append(weaponProfile(champ, "additionalHand"))
champ["A"].append(weaponProfile(champ, "additionalHand"))
deadeye_rangers_braceOfPistols=champ

#thunderers using sheild (parry)
champ={'def_ws': 3, 'S': 3, 'I': 2, 'T': 4, 'armour': 3, 'hatred': ['orcsGoblins'], 'A': [], 'ld': 9}
champ["A"].append(weaponProfile(champ, "singleHand"))
veteran_thunderers_shield=champ

#thunderers using great weapon
champ=copy.deepcopy(veteran_thunderers_shield)
champ.update({'armour': 5})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "great"))
veteran_thunderers_great=champ

#thunderers using brace of pistols
champ=copy.deepcopy(veteran_thunderers_great)
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "additionalHand"))
champ["A"].append(weaponProfile(champ, "additionalHand"))
veteran_thunderers_braceOfPistols=champ

#quarrelers using sheild (parry)
champ={'def_ws': 3, 'S': 3, 'I': 2, 'T': 4, 'armour': 3, 'hatred': ['orcsGoblins'], 'A': [], 'ld': 9}
champ["A"].append(weaponProfile(champ, "singleHand"))
veteran_quarrelers_shield=champ

#quarrelers using great weapon
champ=copy.deepcopy(veteran_quarrelers_shield)
champ.update({'armour': 5})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "great"))
veteran_quarrelers_great=champ

#quarelers using brace of pistols
champ=copy.deepcopy(veteran_quarrelers_great)
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "additionalHand"))
champ["A"].append(weaponProfile(champ, "additionalHand"))
veteran_quarrelers_braceOfPistols=champ

#hammerers using sheild (parry)
champ={'def_ws': 5, 'S': 4, 'I': 3, 'T': 4, 'gromrilArmour': True, 'armour': 3, 'gromrilWeapons': True, 'hatred': ['orcsGoblins'], 'A': [], 'ld': 9, 'veteran': True}
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
champion_hammerers_shield=champ

#hammerers using great hammer
champ=copy.deepcopy(champion_hammerers_shield)
champ.update({'armour': 5})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "greatHammer"))
champ["A"].append(weaponProfile(champ, "greatHammer"))
champion_hammerers_greatHammer=champ

#ironbreakers using sheild (parry)
champ={'def_ws': 5, 'S': 4, 'I': 2, 'T': 4, 'gromrilArmour': True, 'armour': 3, 'conditionalWards': {'nonmagical': 6}, 'gromrilWeapons': True, 'hatred': ['orcsGoblins'], 'A': [], 'ld': 9}
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
ironbeard_ironbreakers_shield=champ

#ironbreakers using brace of drakefire pistols
champ=copy.deepcopy(ironbeard_ironbreakers_shield)
champ.update({'armour': 4})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "additionalHandFlaming"))
champ["A"].append(weaponProfile(champ, "additionalHandFlaming"))
champ["A"].append(weaponProfile(champ, "additionalHandFlaming"))
ironbeard_ironbreakers_braceOfPistols=champ

#irondrakes using brace of drakefire pistols
champ={'def_ws': 4, 'S': 4, 'I': 2, 'T': 4, 'gromrilArmour': True, 'armour': 4, 'conditionalWards': {'nonmagical': 6}, 'hatred': ['orcGoblins'], 'specialA': ['flaming'], 'A': [], 'ld': 9}
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "additionalHandFlaming"))
champ["A"].append(weaponProfile(champ, "additionalHandFlaming"))
ironwarden_irondrakes_braceOfPistols=champ

#miners using great weapon
champ={'def_ws': 4, 'S': 3, 'I': 2, 'T': 4, 'armour': 5, 'hatred': ['orcsGoblins'], 'A': [], 'ld': 9, 'veteran': True}
champ["A"].append(weaponProfile(champ, "great"))
champ["A"].append(weaponProfile(champ, "great"))
prospector_miners_great=champ

#miners using steam drill
champ=copy.deepcopy(prospector_miners_great)
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "steamDrill"))
champ["A"].append(weaponProfile(champ, "steamDrill"))
prospector_miners_steamDrill=champ

#royal clan warriors using sheild (parry)
champ={'def_ws': 4, 'S': 3, 'I': 2, 'T': 4, 'gromrilArmour': True, 'armour': 3, 'gromrilWeapons': True, 'hatred': ['orcsGoblins'], 'A': [], 'ld': 9, 'veteran': True}
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
veteran_royalWarriors_shield=champ

#royal clan warriors using gromril great axe
champ=copy.deepcopy(veteran_royalWarriors_shield)
champ.update({'armour': 5})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "gromrilGreatAxe"))
champ["A"].append(weaponProfile(champ, "gromrilGreatAxe"))
veteran_royalWarriors_greatAxe=champ

#brotherhood of grimnir using single hand weapon (for gromril weapons)
champ={'def_ws': 6, 'S': 4, 'I': 3, 'T': 4, 'gromrilWeapons': True, 'deathblow': True, 'hatred': ['orcsGoblins'], 'specialA': ['slayer'], 'A': [], 'psychImmune': True}
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
shrineKeeper_brotherhood_singleHand=champ

#brotherhood of grimnir with additional hand weapon
champ=copy.deepcopy(shrineKeeper_brotherhood_singleHand)
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "additionalHand"))
champ["A"].append(weaponProfile(champ, "additionalHand"))
champ["A"].append(weaponProfile(champ, "additionalHand"))
shrineKeeper_brotherhood_extraHand=champ

#brotherhood of grimnir using great weapon
champ=copy.deepcopy(shrineKeeper_brotherhood_singleHand)
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "great"))
champ["A"].append(weaponProfile(champ, "great"))
shrineKeeper_brotherhood_great=champ


dwarvenChampions=['elder_longbeard_shield', 'elder_longbeard_great', 'veteran_warriors_shield', 'veteran_warriors_great', 'deadeye_rangers_shield', 'deadeye_rangers_great', 'deadeye_rangers_braceOfPistols', 'veteran_thunderers_shield', 'veteran_thunderers_great', 'veteran_thunderers_braceOfPistols', 'veteran_quarrelers_shield', 'veteran_quarrelers_great', 'veteran_quarrelers_braceOfPistols', 'champion_hammerers_shield', 'champion_hammerers_greatHammer', 'ironbeard_ironbreakers_shield', 'ironbeard_ironbreakers_braceOfPistols', 'ironwarden_irondrakes_braceOfPistols', 'prospector_miners_great', 'prospector_miners_steamDrill', 'veteran_royalWarriors_shield', 'veteran_royalWarriors_greatAxe', 'shrineKeeper_brotherhood_singleHand', 'shrineKeeper_brotherhood_extraHand', 'shrineKeeper_brotherhood_great']



#empire
#warhorse from chaos warriors is used

#state troops using shield (parry)
champ={'def_ws': 3, 'S': 3, 'I': 3, 'T': 3, 'armour': 4, 'A': [], 'ld': 7}
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
sergeant_stateTroops_shield=champ

#state troops using halberds
champ=copy.deepcopy(sergeant_stateTroops_shield)
champ.update({"armour": 6})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "halberd"))
champ["A"].append(weaponProfile(champ, "halberd"))
sergeant_stateTroops_halberd=champ

#veteran state troops using shield (parry)
champ={'def_ws': 4, 'S': 3, 'I': 3, 'T': 3, 'armour': 4, 'A': [], 'ld': 7, 'veteran': True}
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
sergeant_veteranStateTroops_shield=champ

#veteran state troops using halberds
champ=copy.deepcopy(sergeant_veteranStateTroops_shield)
champ.update({"armour": 6})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "halberd"))
champ["A"].append(weaponProfile(champ, "halberd"))
sergeant_veteranStateTroops_halberd=champ

#state missile troops
champ={'def_ws': 3, 'S': 3, 'I': 3, 'T': 3, 'armour': 6, 'A': [], 'ld': 7}
champ["A"].append(weaponProfile(champ, "singleHand"))
sergeant_stateMissileTroops=champ

#free company militia
champ={'def_ws': 3, 'S': 3, 'I': 3, 'T': 3, 'A': [], 'ld': 10}
champ["A"].append(weaponProfile(champ, "additionalHand"))
champ["A"].append(weaponProfile(champ, "additionalHand"))
champ["A"].append(weaponProfile(champ, "additionalHand"))
leader_militia=champ

#empire archers
champ={'def_ws': 3, 'S': 3, 'I': 3, 'T': 3, 'A': [], 'ld': 7}
champ["A"].append(weaponProfile(champ, "singleHand"))
marksman_archer=champ

#outriders with brace of pistols
champ={'def_ws': 3, 'S': 3, 'I': 3, 'T': 3, 'armour': 5, 'A': [], 'ld': 7}
champ["A"].append(weaponProfile(champ, "additionalHand"))
champ["A"].append(weaponProfile(champ, "additionalHand"))
champ["A"].append(weaponProfile(warhorse, "singleHand", ld=champ['ld']))
sharpshooter_outrider=champ

#pistoliers with brace of pistols
champ={'def_ws': 3, 'S': 3, 'I': 3, 'T': 3, 'armour': 5, 'A': [], 'ld': 7}
champ["A"].append(weaponProfile(champ, "additionalHand"))
champ["A"].append(weaponProfile(champ, "additionalHand"))
champ["A"].append(weaponProfile(warhorse, "singleHand", ld=champ['ld']))
veteran_pistolier=champ

#road warden with brace of pistols
champ={'def_ws': 3, 'S': 3, 'I': 3, 'T': 3, 'armour': 5, 'A': [], 'ld': 7}
champ["A"].append(weaponProfile(champ, "additionalHand"))
champ["A"].append(weaponProfile(champ, "additionalHand"))
champ["A"].append(weaponProfile(warhorse, "singleHand", ld=champ['ld']))
captain_roadWarden=champ

#teutogen guard guardians of the temple using wolf hammers
champ={'def_ws': 5, 'S': 3, 'I': 3, 'T': 4, 'armour': 4, 'conditionalWards': {'flaming': 6}, 'specialA': ['guardiansOfTheTemple'], 'A': [], 'ld': 8, 'veteran': True}
champ["A"].append(weaponProfile(champ, "wolfHammer"))
champ["A"].append(weaponProfile(champ, "wolfHammer"))
firstKnight_teutogenGuard=champ

#greatswords using hand weapons
champ={'def_ws': 5, 'S': 4, 'I': 3, 'T': 4, 'armour': 4, 'A': [], 'ld': 8, 'veteran': True}
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
champion_greatswords_singleHand=champ

#greatswords
champ=copy.deepcopy(champion_greatswords_singleHand)
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "great"))
champ["A"].append(weaponProfile(champ, "great"))
champion_greatswords_great=champ

#flagellants
champ={'def_ws': 3, 'S': 3, 'I': 3, 'T': 4, 'conditionalWards': {'nonmagical': 6, 'nonmagicalS5': 5}, 'hatred': ['all'], 'A': [], 'psychImmune': True}
champ["A"].append(weaponProfile(champ, "flail"))
champ["A"].append(weaponProfile(champ, "flail"))
doomProphet_flagellants=champ

#empire knights using hand weapon and shield
champ={'def_ws': 4, 'S': 3, 'I': 3, 'T': 3, 'armour': 3, 'A': [], 'ld': 8}
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(warhorse, "singleHand", ld=champ['ld']))
preceptor_knights_shield=champ

#empire knights using great weapons
champ=copy.deepcopy(preceptor_knights_shield)
champ.update({'armour': 4})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "great"))
champ["A"].append(weaponProfile(champ, "great"))
champ["A"].append(weaponProfile(warhorse, "singleHand", ld=champ['ld']))
preceptor_knights_great=champ

#inner circle knights using hand weapon and shield
champ={'def_ws': 4, 'S': 4, 'I': 4, 'T': 3, 'armour': 2, 'specialA': ['innerCircle'], 'A': [], 'ld': 9, 'veteran': True}
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(warhorse, "singleHand", ld=champ['ld'], veteran=True))
preceptor_innerCircleKnights_shield=champ

#inner circle knights using great weapon
champ=copy.deepcopy(preceptor_innerCircleKnights_shield)
champ.update({'armour': 3})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "great"))
champ["A"].append(weaponProfile(champ, "great"))
champ["A"].append(weaponProfile(warhorse, "singleHand", ld=champ['ld'], veteran=True))
preceptor_innerCircleKnights_great=champ

#empire knights panther
champ=copy.deepcopy(preceptor_knights_shield)
champ.update({'hatred': ['chaosWarriors', 'beastmen', 'daemonic']})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(warhorse, "singleHand", ld=champ['ld']))
preceptor_knightsPanther=champ

#inner circle knights panther
champ=copy.deepcopy(preceptor_innerCircleKnights_shield)
champ.update({'hatred': ['chaosWarriors', 'beastmen', 'daemonic']})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(warhorse, "singleHand", ld=champ['ld']))
preceptor_innerCircleKnightsPanther=champ

#empire knights blazing sun using hand weapon and shield
champ=copy.deepcopy(preceptor_knights_shield)
champ.update({'specialA': ['flaming']})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(warhorse, "singleHand", ld=champ['ld'], veteran=True))
preceptor_knightsBlazingSun_shield=champ

#empire knights blazing sun using great weapons
champ=copy.deepcopy(preceptor_knights_great)
champ.update({'specialA': ['flaming']})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "great"))
champ["A"].append(weaponProfile(champ, "great"))
champ["A"].append(weaponProfile(warhorse, "singleHand", ld=champ['ld']))
preceptor_knightsBlazingSun_great=champ

#inner circle knights blazing sun using hand weapon and shield
champ=copy.deepcopy(preceptor_innerCircleKnights_shield)
champ['specialA'].append('flaming')
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(warhorse, "singleHand", ld=champ['ld'], veteran=True))
preceptor_innerCircleKnightsBlazingSun_shield=champ

#inner circle knights blazing sun using great weapons
champ=copy.deepcopy(preceptor_innerCircleKnights_great)
champ['specialA'].append('flaming')
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "great"))
champ["A"].append(weaponProfile(champ, "great"))
champ["A"].append(weaponProfile(warhorse, "singleHand", ld=champ['ld'], veteran=True))
preceptor_innerCircleKnightsBlazingSun_great=champ

#empire knights fiery heart using hand weapon and shield
champ=copy.deepcopy(preceptor_knights_shield)
champ.update({'hatred': ['orcsGoblins', 'wizards']})
champ.update({'fieryHeart': True})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(warhorse, "singleHand", ld=champ['ld']))
preceptor_knightsFieryHeart_shield=champ

#empire knights fiery heart using great weapons
champ=copy.deepcopy(preceptor_knights_great)
champ.update({'hatred': ['orcsGoblins', 'wizards']})
champ.update({'fieryHeart': True})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "great"))
champ["A"].append(weaponProfile(champ, "great"))
champ["A"].append(weaponProfile(warhorse, "singleHand", ld=champ['ld']))
preceptor_knightsFieryHeart_great=champ

#inner circle knights fiery heart using hand weapon and shield
champ=copy.deepcopy(preceptor_innerCircleKnights_shield)
champ.update({'hatred': ['orcsGoblins', 'wizards']})
champ.update({'fieryHeart': True})
champ['specialA'].append('fieryHeart')
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(warhorse, "singleHand", ld=champ['ld'], veteran=True))
preceptor_innerCircleKnightsFieryHeart_shield=champ

#inner circle knights fiery heart using great weapons
champ=copy.deepcopy(preceptor_innerCircleKnights_great)
champ.update({'hatred': ['orcsGoblins', 'wizards']})
champ.update({'fieryHeart': True})
champ['specialA'].append('fieryHeart')
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "great"))
champ["A"].append(weaponProfile(champ, "great"))
champ["A"].append(weaponProfile(warhorse, "singleHand", ld=champ['ld'], veteran=True))
preceptor_innerCircleKnightsFieryHeart_great=champ

#empire knights morr using hand weapon and shield
champ=copy.deepcopy(preceptor_knights_shield)
champ.update({'hatred': ['undead']})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(warhorse, "singleHand", ld=champ['ld']))
preceptor_knightsMorr_shield=champ

#empire knights morr using great weapons
champ=copy.deepcopy(preceptor_knights_great)
champ.update({'hatred': ['undead']})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "great"))
champ["A"].append(weaponProfile(champ, "great"))
champ["A"].append(weaponProfile(warhorse, "singleHand", ld=champ['ld']))
preceptor_knightsMorr_great=champ

#inner circle knights morr using hand weapon and shield
champ=copy.deepcopy(preceptor_innerCircleKnights_shield)
champ.update({'hatred': ['undead']})
champ.update({'fear': True})
champ['specialA'].append('magical')
champ.update({'conditionalWards': {'nonmagical': 6}})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(warhorse, "singleHand", ld=champ['ld'], veteran=True))
preceptor_innerCircleKnightsMorr_shield=champ

#inner circle knights morr using great weapons
champ=copy.deepcopy(preceptor_innerCircleKnights_great)
champ.update({'hatred': ['undead']})
champ.update({'fear': True})
champ['specialA'].append('magical')
champ.update({'conditionalWards': {'nonmagical': 6}})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "great"))
champ["A"].append(weaponProfile(champ, "great"))
champ["A"].append(weaponProfile(warhorse, "singleHand", ld=champ['ld'], veteran=True))
preceptor_innerCircleKnightsMorr_great=champ

#empire knights white wolf using wolf hammers
champ=copy.deepcopy(preceptor_knights_great)
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "wolfHammer"))
champ["A"].append(weaponProfile(champ, "wolfHammer"))
champ["A"].append(weaponProfile(warhorse, "singleHand", ld=champ['ld']))
preceptor_knightsWhiteWolf_wolfHammer=champ

#inner circle knights white wolf using hand weapon and shield
champ=copy.deepcopy(preceptor_innerCircleKnights_shield)
champ.update({'conditionalWards': {'flaming': 5}})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(warhorse, "singleHand", ld=champ['ld'], veteran=True))
preceptor_innerCircleKnightsWhiteWolf_shield=champ

#inner circle knights wolf using great weapons
champ=copy.deepcopy(preceptor_innerCircleKnights_great)
champ.update({'conditionalWards': {'flaming': 5}})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "great"))
champ["A"].append(weaponProfile(champ, "great"))
champ["A"].append(weaponProfile(warhorse, "singleHand", ld=champ['ld'], veteran=True))
preceptor_innerCircleKnightsWhiteWolf_great=champ

#inner circle knights wolf using wolf hammers
champ=copy.deepcopy(preceptor_innerCircleKnights_great)
champ.update({'conditionalWards': {'flaming': 5}})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "wolfHammer"))
champ["A"].append(weaponProfile(champ, "wolfHammer"))
champ["A"].append(weaponProfile(warhorse, "singleHand", ld=champ['ld'], veteran=True))
preceptor_innerCircleKnightsWhiteWolf_wolfHammer=champ


imperialChampions=['sergeant_stateTroops_shield', 'sergeant_stateTroops_halberd', 'sergeant_veteranStateTroops_shield', 'sergeant_veteranStateTroops_halberd', 'sergeant_stateMissileTroops', 'leader_militia', 'marksman_archer', 'sharpshooter_outrider', 'veteran_pistolier', 'captain_roadWarden', 'firstKnight_teutogenGuard', 'champion_greatswords_singleHand', 'champion_greatswords_great', 'doomProphet_flagellants', 'preceptor_knights_shield', 'preceptor_knights_great', 'preceptor_innerCircleKnights_shield', 'preceptor_innerCircleKnights_great', 'preceptor_knightsPanther', 'preceptor_innerCircleKnightsPanther', 'preceptor_knightsBlazingSun_shield', 'preceptor_knightsBlazingSun_great', 'preceptor_innerCircleKnightsBlazingSun_shield', 'preceptor_innerCircleKnightsBlazingSun_great', 'preceptor_knightsFieryHeart_shield', 'preceptor_knightsFieryHeart_great', 'preceptor_innerCircleKnightsFieryHeart_shield', 'preceptor_innerCircleKnightsFieryHeart_great', 'preceptor_knightsMorr_shield', 'preceptor_knightsMorr_great', 'preceptor_innerCircleKnightsMorr_shield', 'preceptor_innerCircleKnightsMorr_great', 'preceptor_knightsWhiteWolf_wolfHammer', 'preceptor_innerCircleKnightsWhiteWolf_shield', 'preceptor_innerCircleKnightsWhiteWolf_great', 'preceptor_innerCircleKnightsWhiteWolf_wolfHammer']

#high elves
elvenSteed={'specialA': ['mount'], 'def_ws': 3, 'S': 3, 'I': 4}

#lothern sea guard
champ={'def_ws': 4, 'S': 3, 'I': 4, 'elvenReflexes': True, 'martialProwess': True, 'T': 3, 'armour': 4, 'A': [], 'ld': 8}
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
seaMaster_seaGuard=champ

#"spear""men"
champ={'def_ws': 4, 'S': 3, 'I': 4, 'elvenReflexes': True, 'martialProwess': True, 'T': 3, 'armour': 4, 'A': [], 'ld': 8, 'veteran': True}
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
sentinel_elvenSpearman=champ

#archer
champ={'def_ws': 4, 'S': 3, 'I': 4, 'elvenReflexes': True, 'T': 3, 'armour': 6, 'A': [], 'ld': 8, 'veteran': True}
champ["A"].append(weaponProfile(champ, "singleHand"))
sentinel_elvenArcher=champ

#sister of avelorn
champ={'def_ws': 5, 'S': 3, 'I': 5, 'strikesFirst': True, 'T': 3, 'armour': 6, 'ithilmarWeapons': True, 'A': [], 'ld': 8, 'psychImmune': True}
champ["A"].append(weaponProfile(champ, "singleHand"))
highSister_sistersAvelorn=champ

#silver helms
champ={'def_ws': 4, 'S': 3, 'I': 5, 'elvenReflexes': True, 'T': 3, 'armour': 4, 'A': [], 'ld': 8}
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(elvenSteed, "singleHand", ld=champ["ld"]))
highHelm_silverHelms=champ

#ellyrian reavers
champ={'def_ws': 4, 'S': 3, 'I': 4, 'elvenReflexes': True, 'T': 3, 'armour': 6, 'A': [], 'ld': 8}
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(elvenSteed, "singleHand", ld=champ["ld"]))
harbinger_ellyrianReaver=champ

#phoenix guard
champ={'def_ws': 5, 'S': 3, 'I': 5, 'elvenReflexes': True, 'martialProwess': True, 'T': 3, 'armour': 4, 'conditionalWards': {'nonmagical': 6, 'flaming': 5}, 'A': [], 'ld': 9, 'veteran': True, 'fear': True}
champ["A"].append(weaponProfile(champ, "ceremonialHalberd"))
champ["A"].append(weaponProfile(champ, "ceremonialHalberd"))
flameKeeper_phoenixGuard=champ

#swordmaster of hoeth
champ={'def_ws': 6, 'S': 3, 'I': 6, 'elvenReflexes': True, 'T': 3, 'armour': 5, 'specialA': ["cleavingBlow"], 'A': [], 'ld': 8}
champ["A"].append(weaponProfile(champ, "hoethSword"))
champ["A"].append(weaponProfile(champ, "hoethSword"))
bladelord_hoethSwordmaster=champ

#white lions of chrase using hand weapon
champ={'def_ws': 5, 'S': 4, 'I': 5, 'elvenReflexes': True, 'T': 3, 'armour': 4, 'A': [], 'ld': 8, 'veteran': True}
champ["A"].append(weaponProfile(champ, "chracianGreatBlade"))
champ["A"].append(weaponProfile(champ, "chracianGreatBlade"))
guardian_whiteLion_singleHand=champ

#white lions of chrase using chracian great blade
champ=copy.deepcopy(guardian_whiteLion_singleHand)
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "chracianGreatBlade"))
champ["A"].append(weaponProfile(champ, "chracianGreatBlade"))
guardian_whiteLion_chracianGreat=champ

#shadow warriors
champ={'def_ws': 5, 'S': 3, 'I': 5, 'elvenReflexes': True, 'T': 3, 'armour': 4, 'ithilmarWeapons': True, 'A': [], 'ld': 8, 'veteran': True}
champ["A"].append(weaponProfile(champ, "singleHand"))
shadowWalker_shadowWarrior=champ

#dragon princes
champ={'def_ws': 5, 'S': 3, 'I': 5, 'elvenReflexes': True, 'T': 3, 'armour': 2, 'ithilmarWeapons': True, 'ward': 6, 'A': [], 'ld': 9}
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(elvenSteed, "singleHand", ld=champ["ld"]))
drakemaster_dragonPrince=champ

#chracian woods"man" using hand weapon
champ={'def_ws': 4, 'S': 4, 'I': 4, 'elvenReflexes': True, 'T': 3, 'armour': 4, 'A': [], 'ld': 8}
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
captain_chracianWoodsman_singleHand=champ

#chracian woods"man" using chracian great blades
champ=copy.deepcopy(captain_chracianWoodsman_singleHand)
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "chracianGreatBlade"))
champ["A"].append(weaponProfile(champ, "chracianGreatBlade"))
captain_chracianWoodsman_chracianGreat=champ

#lion guard using hand weapon
champ={'def_ws': 6, 'S': 4, 'I': 5, 'elvenReflexes': True, 'T': 3, 'armour': 4, 'A': [], 'ld': 9, 'veteran': True}
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
captain_lionGuard_singleHand=champ

#lion guard using chracian great blade
champ=copy.deepcopy(captain_lionGuard_singleHand)
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "chracianGreatBlade"))
champ["A"].append(weaponProfile(champ, "chracianGreatBlade"))
captain_lionGuard_chracianGreat=champ

#ships company midshipman
champ={'def_ws': 4, 'S': 3, 'I': 4, 'elvenReflexes': True, 'T': 3, 'armour': 4, 'A': [], 'ld': 8, 'veteran': True}
champ["A"].append(weaponProfile(champ, "singleHand"))
midshipman_shipsCompany=champ

#ships company bosun
champ=copy.deepcopy(midshipman_shipsCompany)
champ["A"].append(weaponProfile(champ, "singleHand"))
bosun_shipsCompany=champ


highElvenChampions=['seaMaster_seaGuard', 'sentinel_elvenSpearman', 'sentinel_elvenArcher', 'highSister_sistersAvelorn', 'highHelm_silverHelms', 'harbinger_ellyrianReaver', 'flameKeeper_phoenixGuard', 'bladelord_hoethSwordmaster', 'guardian_whiteLion_singleHand', 'guardian_whiteLion_chracianGreat', 'shadowWalker_shadowWarrior', 'drakemaster_dragonPrince', 'captain_chracianWoodsman_singleHand', 'captain_chracianWoodsman_chracianGreat', 'captain_lionGuard_singleHand', 'captain_lionGuard_chracianGreat', 'midshipman_shipsCompany', 'bosun_shipsCompany']


#bretonnia excluding knightly virtues
#warhorse from chaos warriors is used

#peasant bowmen
champ={'def_ws': 2, 'S': 3, 'I': 3, 'T': 3, 'armour': 6, 'A': [], 'ld': 7}
champ["A"].append(weaponProfile(champ, "singleHand"))
villein_bowmen=champ

#men at arms yeoman using hand weapon and shield
champ={'def_ws': 2, 'S': 3, 'I': 3, 'T': 3, 'armour': 4, 'A': [], 'ld': 9}
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
yeoman_manAtArms_shield=champ

#men at arms yeoman using polearm two handed
champ=copy.deepcopy(yeoman_manAtArms_shield)
champ.update({"armour": 6})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "polearm"))
champ["A"].append(weaponProfile(champ, "polearm"))
yeoman_manAtArms_polearm=champ

#men at arms grail monk using polearm two handed
champ=copy.deepcopy(yeoman_manAtArms_shield)
champ.update({"I": 2})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
grailMonk_manAtArms_shield=champ

#men at arms grail monk using polearm two handed
champ=copy.deepcopy(grailMonk_manAtArms_shield)
champ.update({"armour": 6})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "polearm"))
champ["A"].append(weaponProfile(champ, "polearm"))
grailMonk_manAtArms_polearm=champ

#knights of the realm on foot using hand weapon and shield with blessing
champ={'def_ws': 4, 'S': 3, 'I': 3, 'T': 3, 'armour': 3, 'conditionalWards': {'S5': 5}, 'ward': 6, 'A': [], 'ld': 8}
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
firstKnight_knightsOnFoot_shield=champ

#knights of the realm on foot using great weapon with blessing
champ=copy.deepcopy(firstKnight_knightsOnFoot_shield)
champ.update({"update": 5})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "great"))
champ["A"].append(weaponProfile(champ, "great"))
firstKnight_knightsOnFoot_great=champ

#mounted knights of the realm with blessing (with barding instead of parry)
champ=copy.deepcopy(firstKnight_knightsOnFoot_shield)
champ["A"].append(weaponProfile(warhorse, "singleHand", ld=champ["ld"]))
firstKnight_mountedKnights=champ

#knights errant with blessing
champ={'def_ws': 3, 'S': 3, 'I': 3, 'T': 3, 'armour': 2, 'conditionalWards': {'S5': 5}, 'ward': 6, 'A': [], 'ld': 7}
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(warhorse, "singleHand", ld=champ["ld"]))
gallant_knightsErrant=champ

#squires
champ={'def_ws': 3, 'S': 3, 'I': 3, 'T': 3, 'A': [], 'ld': 7}
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
esquire_squire=champ

#mounted yeomen
champ={'def_ws': 3, 'S': 3, 'I': 3, 'T': 3, 'armour': 4, 'A': [], 'ld': 6}
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(warhorse, "singleHand", ld=champ["ld"]))
warden_mountedYeomen=champ

#questing knights using hand weapon and shield with blessing
champ={'def_ws': 5, 'S': 4, 'I': 4, 'T': 3, 'armour': 3, 'conditionalWards': {'S5': 5}, 'ward': 6, 'A': [], 'ld': 8, 'questingVow': True}
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(warhorse, "singleHand", ld=champ["ld"], questingVow=True))
paragon_questingKnight_shield=champ

#questing knights using great weapons with blessing
champ=copy.deepcopy(paragon_questingKnight_shield)
champ.update({'armour': 4})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "great"))
champ["A"].append(weaponProfile(champ, "great"))
champ["A"].append(weaponProfile(warhorse, "singleHand", ld=champ["ld"], questingVow=True))
paragon_questingKnight_great=champ

#grail knight with blessing
champ={'def_ws': 6, 'S': 4, 'I': 5, 'T': 4, 'armour': 3, 'conditionalWards': {'S5': 5}, 'ward': 6, 'magicAttacks': True, 'A': [], 'ld': 9, 'psychImmune': True}
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(warhorse, "singleHand", ld=champ["ld"], psychImmune=True))
grailGuardian_grailKnights=champ

#yeomen guard warden using hand weapon and shield
champ={'def_ws': 3, 'S': 3, 'I': 3, 'T': 3, 'armour': 4, 'A': [], 'ld': 9, 'veteran': True}
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
warden_yeomenGuard_shield=champ

#yeomen guard warden using halberd (above two handed polearm by armour bane)
champ=copy.deepcopy(warden_yeomenGuard_shield)
champ.update({'armour': 6})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "halberd"))
champ["A"].append(weaponProfile(champ, "halberd"))
warden_yeomenGuard_halberd=champ

#yeomen guard grail monk using hand weapon and shield
champ=copy.deepcopy(warden_yeomenGuard_shield)
champ.update({'I': 2})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
grailMonk_yeomenGuard_shield=champ

#yeomen guard grail monk using halberd (above two handed polearm by armour bane)
champ=copy.deepcopy(warden_yeomenGuard_halberd)
champ.update({'I': 2})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "halberd"))
champ["A"].append(weaponProfile(champ, "halberd"))
grailMonk_yeomenGuard_halberd=champ

#border princes brigand using hand weapon and shield
champ={'def_ws': 3, 'S': 3, 'I': 3, 'T': 3, 'armour': 4, 'A': [], 'ld': 10}
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
desperado_brigand_shield=champ

#border princes brigand using additional hand weapon
champ=copy.deepcopy(desperado_brigand_shield)
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "additionalHand"))
champ["A"].append(weaponProfile(champ, "additionalHand"))
champ["A"].append(weaponProfile(champ, "additionalHand"))
desperado_brigand_extraHand=champ

bretonnianChampions=['villein_bowmen', 'yeoman_manAtArms_shield', 'yeoman_manAtArms_polearm', 'grailMonk_manAtArms_shield', 'grailMonk_manAtArms_polearm', 'firstKnight_knightsOnFoot_shield', 'firstKnight_knightsOnFoot_great', 'firstKnight_mountedKnights', 'gallant_knightsErrant', 'esquire_squire', 'warden_mountedYeomen', 'paragon_questingKnight_shield', 'paragon_questingKnight_great', 'grailGuardian_grailKnights', 'warden_yeomenGuard_shield', 'warden_yeomenGuard_halberd', 'grailMonk_yeomenGuard_shield', 'grailMonk_yeomenGuard_halberd', 'desperado_brigand_shield', 'desperado_brigand_extraHand']


#wood elves excluding spites
#elvenSteed from high elves is used
woodElvenSteed={'specialA': ['mount'], 'def_ws': 3, 'S': 4, 'I': 4}

#atylwyth glade guard / deepwood scout
champ={'def_ws': 4, 'S': 3, 'I': 4, 'elvenReflexes': True, 'T': 3, 'specialA': ['kinbandAtylwyth'], 'A': [], 'ld': 8}
champ["A"].append(weaponProfile(champ, "singleHand"))
lordsBowman_atylwyth=champ

#torgovann (hand weapon) glade guard / deepwood scout
champ=copy.deepcopy(lordsBowman_atylwyth)
champ["specialA"]=[]
champ.update({'kinbandTorgovann': True})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "singleHand"))
lordsBowman_torgovann=champ

#atylwyth eternal guard
champ={'def_ws': 5, 'S': 3, 'I': 4, 'elvenReflexes': True, 'martialProwess': True, 'T': 3, 'armour': 4, 'specialA': ['kinbandAtylwyth'], 'A': [], 'ld': 9, 'veteran': True}
champ["A"].append(weaponProfile(champ, "asraiSpear"))
champ["A"].append(weaponProfile(champ, "asraiSpear"))
warden_eternalGuard_atylwyth=champ

#torgovann eternal guard
champ=copy.deepcopy(warden_eternalGuard_atylwyth)
champ["specialA"]=[]
champ.update({'kinbandTorgovann': True})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "asraiSpear"))
champ["A"].append(weaponProfile(champ, "asraiSpear"))
warden_eternalGuard_torgovann=champ

#dryad
champ={'def_ws': 4, 'S': 3, 'I': 4, 'T': 4, 'armour': 6, 'regen': 6, 'magicAttacks': True, 'armourBane': 1, 'A': [], 'ld': 8, 'psychImmune': True, 'fear': True}
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
nymph_dryad=champ

#atylwyth glade rider
champ={'def_ws': 4, 'S': 3, 'I': 4, 'elvenReflexes': True, 'T': 3, 'specialA': ['kinbandAtylwyth'], 'A': [], 'ld': 8}
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(elvenSteed | {'specialA': ['kinbandAtylwyth']}, "singleHand", ld=champ["ld"]))
knight_gladeRider_atylwyth=champ

#torgovann (hand weapon) glade rider
champ=copy.deepcopy(knight_gladeRider_atylwyth)
champ["specialA"]=[]
champ.update({'kinbandTorgovann': True})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(elvenSteed, "singleHand", ld=champ["ld"]))
knight_gladeRider_torgovann=champ

#atylwyth wildwood rangers using hand weapon and shield
champ={'def_ws': 5, 'S': 3, 'I': 4, 'elvenReflexes': True, 'wildwoodGuardiansA': {}, 'T': 3, 'armour': 4, 'specialA': ['kinbandAtylwyth'], 'A': [], 'ld': 9, 'psychImmune': True}
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["wildwoodGuardiansA"]=weaponProfile(champ, "singleHand")
warden_wildwoodRangers_atylwyth_shield=champ

#torgovann wildwood rangers using hand weapon and shield
champ=copy.deepcopy(warden_wildwoodRangers_atylwyth_shield)
champ["specialA"]=[]
champ.update({'kinbandTorgovann': True})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["wildwoodGuardiansA"]=weaponProfile(champ, "singleHand")
warden_wildwoodRangers_torgovann_shield=champ

#atylwyth wildwood rangers using rangers glaive
champ=copy.deepcopy(warden_wildwoodRangers_atylwyth_shield)
champ.update({'armour': 6})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "rangerGlaive"))
champ["A"].append(weaponProfile(champ, "rangerGlaive"))
champ["wildwoodGuardiansA"]=weaponProfile(champ, "rangerGlaive")
warden_wildwoodRangers_atylwyth_glaive=champ

#torgovann wildwood rangers using rangers glaive
champ=copy.deepcopy(warden_wildwoodRangers_atylwyth_glaive)
champ["specialA"]=[]
champ.update({'kinbandTorgovann': True})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "rangerGlaive"))
champ["A"].append(weaponProfile(champ, "rangerGlaive"))
champ["wildwoodGuardiansA"]=weaponProfile(champ, "rangerGlaive")
warden_wildwoodRangers_torgovann_glaive=champ

#wardancer using whirling death
champ={'def_ws': 6, 'S': 4, 'I': 6, 'strikesFirst': True, 'T': 3, 'ward': 6, 'whirlingDeath': True, 'A': [], 'ld': 8, 'psychImmune': True}
champ["A"].append(weaponProfile(champ, "additionalHand"))
champ["A"].append(weaponProfile(champ, "additionalHand"))
champ["A"].append(weaponProfile(champ, "additionalHand"))
champ["A"].append(weaponProfile(champ, "additionalHand"))
bladesinger_whirlingDeath=champ

#wardancer using woven mist
champ=copy.deepcopy(bladesinger_whirlingDeath)
champ.update({'whirlingDeath': False})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "additionalHand"))
champ["A"].append(weaponProfile(champ, "additionalHand"))
champ["A"].append(weaponProfile(champ, "additionalHand"))
champ["A"].append(weaponProfile(champ, "additionalHand"))
champ.update({'wovenMist': True})
bladesinger_wovenMist=champ

#wardancer using storm of blades
champ=copy.deepcopy(bladesinger_wovenMist)
champ.update({'wovenMist': False})
champ["A"].append(weaponProfile(champ, "additionalHand"))
bladesinger_stormOfBlades=champ

#wardancer using the shadows coil
champ=copy.deepcopy(bladesinger_wovenMist)
champ.update({'wovenMist': False})
champ.update({'ward': 4})
bladesinger_theShadowsCoil=champ

#wild rider
champ={'def_ws': 5, 'S': 4, 'I': 5, 'elvenReflexes': True, 'T': 3, 'armour': 5, 'ward': 6, 'A': [], 'ld': 9, 'fear': True}
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(woodElvenSteed, "singleHand", ld=9, fear=True))
wildHunter_wildRiders=champ

#sister of the thorn (probably deepwood coven doesn't work here, but i'm not sure)
champ={'def_ws': 4, 'S': 3, 'I': 4, 'elvenReflexes': True, 'T': 3, 'ward': 4, "poison": True, 'A': [], 'ld': 9}
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(woodElvenSteed, "singleHand", ld=9, fear=True))
handmaiden_sisterThorn=champ

#waywatcher
champ={'def_ws': 4, 'S': 3, 'I': 5, 'elvenReflexes': True, 'T': 3, 'A': [], 'ld': 9, 'veteran': True}
champ["A"].append(weaponProfile(champ, "singleHand"))
sentinel_waywatcher=champ

#guardian of talsyn
champ={'def_ws': 5, 'S': 3, 'I': 4, 'elvenReflexes': True, 'martialProwess': True, 'T': 3, 'armour': 4, 'A': [], 'ld': 9, 'veteran': True}
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
watchmaster_talsynGuardian=champ

woodElvenChampions=['lordsBowman_atylwyth', 'lordsBowman_torgovann', 'warden_eternalGuard_atylwyth', 'warden_eternalGuard_torgovann', 'nymph_dryad', 'knight_gladeRider_atylwyth', 'knight_gladeRider_torgovann', 'warden_wildwoodRangers_atylwyth_shield', 'warden_wildwoodRangers_torgovann_shield', 'warden_wildwoodRangers_atylwyth_glaive', 'warden_wildwoodRangers_torgovann_glaive', 'bladesinger_whirlingDeath', 'bladesinger_wovenMist', 'bladesinger_stormOfBlades', 'bladesinger_theShadowsCoil', 'wildHunter_wildRiders', 'handmaiden_sisterThorn', 'sentinel_waywatcher', 'watchmaster_talsynGuardian']


#border princes (excluding units from other armies)
#warhorse from chaos warriors is used

#sellsword infantry using hand weapon and shield (parry)
champ={'def_ws': 3, 'S': 3, 'I': 3, 'T': 3, 'armour': 3, 'A': [], 'ld': 9}
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
officer_sellsword_shield=champ

#sellsword infantry using halberd
champ=copy.deepcopy(officer_sellsword_shield)
champ.update({'armour': 5})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "halberd"))
champ["A"].append(weaponProfile(champ, "halberd"))
officer_sellsword_halberd=champ

#sellsword infantry using great weapon
champ=copy.deepcopy(officer_sellsword_halberd)
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "great"))
champ["A"].append(weaponProfile(champ, "great"))
officer_sellsword_great=champ

#veteran sellsword using hand weapon and shield (parry)
champ={'def_ws': 4, 'S': 3, 'I': 3, 'T': 3, 'armour': 3, 'A': [], 'ld': 9, 'veteran': True}
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
officer_veteranSellsword_shield=champ

#veteran sellsword using halberd
champ=copy.deepcopy(officer_veteranSellsword_shield)
champ.update({'armour': 4})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "halberd"))
champ["A"].append(weaponProfile(champ, "halberd"))
officer_veteranSellsword_halberd=champ

#veteran sellsword using great weapon
champ=copy.deepcopy(officer_veteranSellsword_halberd)
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "great"))
champ["A"].append(weaponProfile(champ, "great"))
officer_veteranSellsword_great=champ

#hireling outrider using hand weapon and shield
champ={'def_ws': 3, 'S': 3, 'I': 3, 'T': 3, 'armour': 4, 'A': [], 'ld': 7}
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(warhorse, "singleHand", ld=champ["ld"]))
captain_hirelingOutrider_shield=champ

#hirling outrider using brace of pistols
champ=copy.deepcopy(captain_hirelingOutrider_shield)
champ.update({'armour': 5})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "additionalHand"))
champ["A"].append(weaponProfile(champ, "additionalHand"))
champ["A"].append(weaponProfile(warhorse, "singleHand", ld=champ["ld"]))
captain_hirelingOutrider_braceOfPistols=champ

#freeblade knight using hand weapon and shield
champ={'def_ws': 4, 'S': 3, 'I': 3, 'T': 3, 'armour': 3, 'A': [], 'ld': 8}
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(warhorse, "singleHand", ld=champ["ld"]))
commander_freebladeKnights_shield=champ

#freeblade knight using great weapon
champ=copy.deepcopy(commander_freebladeKnights_shield)
champ.update({'armour': 4})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "great"))
champ["A"].append(weaponProfile(champ, "great"))
champ["A"].append(weaponProfile(warhorse, "singleHand", ld=champ["ld"]))
commander_freebladeKnights_great=champ

#veteran freeblade using hand weapon and shield
champ={'def_ws': 4, 'S': 4, 'I': 3, 'T': 3, 'armour': 2, 'A': [], 'ld': 8, 'veteran': True}
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(warhorse, "singleHand", ld=champ["ld"]))
commander_veteranFreeblade_shield=champ

#veteran freeblade using great weapon
champ=copy.deepcopy(commander_veteranFreeblade_shield)
champ.update({'armour': 3})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "great"))
champ["A"].append(weaponProfile(champ, "great"))
champ["A"].append(weaponProfile(warhorse, "singleHand", ld=champ["ld"]))
commander_veteranFreeblade_great=champ

renegadeChampions=['officer_sellsword_shield', 'officer_sellsword_halberd', 'officer_sellsword_great', 'officer_veteranSellsword_shield', 'officer_veteranSellsword_halberd', 'officer_veteranSellsword_great', 'captain_hirelingOutrider_shield', 'captain_hirelingOutrider_braceOfPistols', 'commander_freebladeKnights_shield', 'commander_freebladeKnights_great', 'commander_veteranFreeblade_shield', 'commander_veteranFreeblade_great']


#cathay
#warhorse from chaos warriors is used

#peasant levy
champ={'def_ws': 2, 'S': 3, 'I': 3, 'T': 3, 'armour': 6, 'A': [], 'ld': 9}
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
elder_peasant=champ

#celestial dragon guard jade warrior using hand weapon and shield (parry)
champ={'def_ws': 5, 'S': 3, 'I': 3, 'T': 3, 'armour': 3, 'defensiveStance': True, 'ward': 6, 'A': [], 'ld': 9}
champ["A"].append(weaponProfile(champ, "singleHand"))
champ["A"].append(weaponProfile(champ, "singleHand"))
officer_jadeWarrior_shield=champ

#celestial dragon guard jade warrior using halberd
champ=copy.deepcopy(officer_jadeWarrior_shield)
champ.update({'armour': 5})
champ["A"]=[]
champ["A"].append(weaponProfile(champ, "halberd"))
champ["A"].append(weaponProfile(champ, "halberd"))
officer_jadeWarrior_halberd=champ

#celestial dragon guard jade lancer
champ={'def_ws': 5, 'S': 3, 'I': 3, 'T': 3, 'armour': 3, 'ward': 6, 'A': [], 'ld': 10}
champ["A"].append(weaponProfile(champ, "cathayanLance"))
champ["A"].append(weaponProfile(champ, "cathayanLance"))
champ["A"].append(weaponProfile(warhorse, "singleHand", ld=champ["ld"]))
officer_jadeLancer=champ

#iron hail gunner
champ={'def_ws': 3, 'S': 3, 'I': 3, 'T': 3, 'armour': 6, 'A': [], 'ld': 7}
champ["A"].append(weaponProfile(champ, "singleHand"))
marksman_ironHailGunner=champ

cathayanChampions=['elder_peasant', 'officer_jadeWarrior_shield', 'officer_jadeWarrior_halberd', 'officer_jadeLancer', 'marksman_ironHailGunner']


#wolves of the sea, checking how things work with just marks/cults, excluding magic weapons and chaotic traits
seawolfGenericChampions=['champion_chaosWarrior_shield_nurgle', 'champion_chaosWarrior_shield_slaanesh', 'champion_chaosWarrior_extraHand_nurgle', 'champion_chaosWarrior_extraHand_slaanesh', 'champion_chaosWarrior_great_nurgle', 'champion_chaosWarrior_great_slaanesh', 'champion_chaosWarrior_halberd_nurgle', 'champion_chaosWarrior_halberd_slaanesh', 'headman_marauder_shield_hound', 'headman_marauder_shield_crow', 'headman_marauder_shield_serpent', 'headman_marauder_shield_raptor', 'horsemaster_marauder_shield_hound', 'horsemaster_marauder_shield_crow', 'horsemaster_marauder_shield_serpent', 'horsemaster_marauder_shield_raptor', 'headman_marauder_flail_hound', 'headman_marauder_flail_crow', 'headman_marauder_flail_serpent', 'headman_marauder_flail_raptor', 'horsemaster_marauder_flail_hound', 'horsemaster_marauder_flail_crow', 'horsemaster_marauder_flail_serpent', 'horsemaster_marauder_flail_raptor', 'headman_marauder_great_hound', 'headman_marauder_great_crow', 'headman_marauder_great_serpent', 'headman_marauder_great_raptor', 'champion_chaosWarrior_shield_undivided', 'champion_chaosWarrior_extraHand_undivided', 'champion_chaosWarrior_great_undivided', 'champion_chaosWarrior_halberd_undivided', 'headtaker_berserker_extraHand', 'headtaker_berserker_flail', 'firstSword_huscarl_shield_undivided', 'firstSword_huscarl_shield_nurgle', 'firstSword_huscarl_sheild_slaanesh', 'firstSword_huscarl_flail_undivided', 'firstSword_huscarl_flail_nurgle', 'firstSword_huscarl_flail_slaanesh']

genericOpponents=tombKingChampions+greenskinChampions+beastmenChampions+warriorsOfChaosChampions+dwarvenChampions+imperialChampions+highElvenChampions+bretonnianChampions+woodElvenChampions+renegadeChampions+cathayanChampions



print("opponent V / champ ->, ", end="")
for champ in seawolfGenericChampions:
    print(champ+" won, "+champ+" lost, "+champ+" drawn, ", end="")
print("")
for opp in genericOpponents:
    print(opp+", ", end="")
    for champ in seawolfGenericChampions:
        res=simulateDuel(globals()[champ], globals()[opp])
        print(str(res[0])+", "+str(res[1])+", "+str(res[2])+", ", end="")
    print("")



#example used for testing different abilities:
#testChamp={'def_ws': 3, 'S': 3, 'I': 5, 'T': 3, 'wildwoodGuardiansA': {'ws': 3, 'S': 3, 'I': 5, 'ldFailChance': 0}, 'A': [{'ws': 3, 'S': 3, 'I': 5, 'ldFailChance': 0}], 'ld': 7}
#testOpp={'def_ws': 3, 'S': 3, 'I': 4, 'T': 3, 'A': [{'ws': 3, 'S': 3, 'I': 4, 'ldFailChance': .5133}], 'ld': 7, 'fear': False}
#result=simulateDuel(testChamp,testOpp)
#print("")
#print(result)

