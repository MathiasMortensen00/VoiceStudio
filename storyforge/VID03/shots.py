# VID-03 shotliste: (kapitel, anker-frase i speaken, prompt). Billedet vises fra ankeret til næste anker.
import json
S=("Single frame, not a grid, not a storyboard. Same characters, building and art style as the reference images, but do not copy their exact composition. Mature 2D animated illustration, cinematic, "
   "clean hand-drawn lines, flat painted shading, limited palette, deep shadows, realistic proportions, restrained expressions, "
   "no text, no captions, no watermark. ")
NIGHT="Night during a total blackout, deep blue-black tones. No electric lights or lamps are on anywhere unless the scene names them; light only from a flashlight, candle or moonlight. "
DAY="Brutal heat wave daylight, washed-out pale yellow and white glare, hard shadows. "
YOU="the narrator, a man in his early thirties with dark curly hair and stubble, in a sweat-darkened grey t-shirt"
DEV="Dev, a tired South Asian man in his late thirties with a short beard, in a beige short-sleeved shirt"
RUIZ="Mrs. Ruiz, a frail Latina woman of about eighty with white hair in a bun, in a burgundy wool cardigan"
KIDS="Dev's two small children, a boy about six and a girl about four"
BLD="the old seven-storey brick apartment building around an inner courtyard, fire escapes, window air conditioners, a water tower on the roof"
LAMP="the single warm lamp-lit window on the fifth floor across the courtyard"
T=[
# 0 cold open
(0,"If the power",DAY+"Close-up of a hand hesitating on a closed fridge door in a dark sweltering kitchen, beads of condensation on the door, a dead digital clock showing blank."),
(0,"In a city without power",NIGHT+"Wide aerial view of a huge American city completely dark under an orange heat haze, only a few car headlights, no lit windows anywhere."),
(0,"This is thirty days",NIGHT+"Wide shot of "+BLD+", every window black, "+YOU+" small on a sixth-floor balcony."),
(0,"Every night at nine",NIGHT+"Medium shot of "+LAMP+", a lamp and an empty wooden chair visible inside, everything else pitch black."),
# 1 hour 0
(1,"It starts on the hottest",DAY+"Golden-hour exterior of "+BLD+", heat shimmer rising from the courtyard, every air conditioner dripping, people fanning themselves on balconies."),
(1,"Then the hum stops",NIGHT+"Interior of a small apartment at dusk, "+YOU+" on the couch looking up as the ceiling fan slows to a stop and the TV goes black."),
(1,"Across the courtyard",NIGHT+"Wide shot of the courtyard at the exact moment every window goes dark at once, last light fading on the bricks."),
(1,"Your phone still works",NIGHT+"Close-up of a phone screen glow lighting "+YOU+"'s face in the dark, a news alert about substation failures, battery icon at sixty percent (icon only, no readable words)."),
# 2 hour 1
(2,"What you do in the next",NIGHT+"Neighbors on many balconies holding up glowing phones filming the dark city, seen from "+YOU+"'s balcony."),
(2,"You go to the bathroom",NIGHT+YOU+" in a dark bathroom lit by a flashlight held in his teeth, turning on the bathtub tap, water gushing."),
(2,"In most cities",NIGHT+"Clean stylized cutaway cross-section of a seven-storey apartment building: water rising from the street main to about the sixth floor, an electric booster pump in the basement shown dead and dark, upper pipes empty."),
(2,"So you plug the bathtub",NIGHT+"Kitchen floor covered with every pot, bottle and bucket being filled, "+YOU+" rushing between sink and floor."),
(2,"the tap coughs",NIGHT+"Extreme close-up of a kitchen tap spitting a last splash of air and water, then dry."),
(2,"Forty gallons in the tub",NIGHT+"Overhead view of a full bathtub of still water lit by a flashlight, rows of filled bottles beside it on the tile floor."),
(2,"That number on the floor",NIGHT+YOU+" sitting on the bathroom floor with his back to the full tub, staring at it, flashlight beside him."),
# 3 hour 6
(3,"By midnight",NIGHT+YOU+" lying on the floor of a stifling apartment, sweat-soaked, window open, no breeze, a dead fan beside him."),
(3,"You take stock",NIGHT+"Top-down flat-lay on a kitchen table lit by a flashlight: four cans of beans, two cans of tuna, a bag of rice, half a jar of peanut butter, crackers, coffee, a small camping stove with two gas canisters, a radio and six batteries."),
(3,"The gas is the problem",NIGHT+"Close-up of a small blue camping stove flame under a dented pot of water, two small gas canisters beside it."),
(3,"The freezer you don't touch",NIGHT+"A closed freezer door with a strip of duct tape across it and a hand-drawn X, condensation on the handle."),
(3,"Then you tear",DAY+YOU+" taping crinkled aluminum foil over the inside of the west windows, shiny side facing out, blinding sun glare behind it."),
(3,"And at the kitchen table",NIGHT+YOU+" at the kitchen table writing on a small notepad by flashlight, a full water jug in front of him (no readable text)."),
(3,"At nine o'clock, you see it",NIGHT+"View from "+YOU+"'s window across the dark courtyard: "+LAMP+" glowing steady and electric."),
(3,"Not a candle",NIGHT+"Closer view into "+LAMP+": a warm fabric lampshade, a curtain half drawn, the room beyond in shadow."),
# 4 day 2
(4,"On the second day",DAY+"A cell tower on a rooftop against a white hot sky, its small status light blinking out."),
(4,"Your phone shows one bar",NIGHT+"Close-up of a phone with zero signal bars and a red failed-message icon (no readable text)."),
(4,"So you stop calling",NIGHT+"Close-up of thumbs typing a short text message on a phone, screen glow in the dark."),
(4,"once a day, at dawn",DAY+"Pale dawn, "+YOU+" holding a phone up at an open window, the city skyline silent and grey."),
(4,"Delivered",DAY+"Extreme close-up of a phone screen at dawn showing a sent message bubble with a small tick mark under it, soft relief in the light (no readable words)."),
(4,"The radio says",NIGHT+"A battery radio on a windowsill, its tuning dial glowing faintly, "+YOU+" listening in the dark."),
(4,"When power lines get hot",DAY+"Stylized illustration of high-voltage power lines sagging low in brutal heat into overgrown green trees, a bright blue spark where they touch."),
(4,"Not that long ago",NIGHT+"A dim control room with glowing monitors, one alarm panel dark, an operator unaware, a map of a power grid on the wall."),
(4,"You open the freezer exactly once",NIGHT+YOU+" sitting on the kitchen floor eating melting ice cream straight from the tub with a spoon, freezer door open, cold fog spilling out."),
(4,"At nine o'clock, the window",NIGHT+YOU+" at his window holding a wristwatch up, watching "+LAMP+" across the courtyard."),
# 5 day 4
(5,"On the fourth day",DAY+"Early morning city street, corner shop with plywood over the windows, its owner sitting in the doorway with a baseball bat across his knees."),
(5,"Nobody has cash",DAY+"Close-up of a dead ATM screen and a dead card reader, a small hand-written cash only sign taped above (sign blurred, unreadable)."),
(5,"On a wall",DAY+"Black spray paint on a brick wall showing a crude water drop and a dollar sign, hard sun, a few people passing with empty jugs."),
(5,"At the gas station",DAY+"A long line of parked cars at a gas station with dark pumps, drivers standing beside their cars in the heat."),
(5,"That's what changes",DAY+"A tense street scene: neighbors arguing over a water jug, others watching from doorways, a shift in faces from waiting to fear."),
(5,"On your way back",DAY+"A kind middle-aged woman outside a building handing out ice pops from a cooler to children, not looking up."),
(5,"On your landing",DAY+"Same composition as the stairwell reference: "+YOU+" in his half-open door, facing "+DEV+" holding an empty water jug, pleading, "+KIDS+" peeking from their doorway."),
(5,"Behind your door",NIGHT+"Close-up of the full bathtub of water behind a closed bathroom door, a sliver of light under the door."),
(5,"That night",NIGHT+"The landing seen from "+YOU+"'s peephole: "+DEV+" nailing a board across his own apartment door by candlelight."),
(5,"The curtain that has always",NIGHT+LAMP+" now with the curtain pulled fully open, the empty room and lamp clearly visible."),
# 6 day 7
(6,"By the seventh day",DAY+"Inside the apartment, heat visible as shimmer, "+YOU+" lying motionless on the floor, curtains glowing white with sun."),
(6,"You cool down",DAY+"A wet bedsheet hanging in an open window, a faint breeze moving it, "+YOU+" with his feet in a bowl of water and a wet cloth on his neck."),
(6,"Mrs. Ruiz",DAY+YOU+" lying on the floor staring up at the ceiling, listening, a water stain above him, silence."),
(6,"One summer in Chicago",DAY+"Muted, respectful illustration of a 1990s Chicago brick street in a heat wave, closed windows, an empty folding chair, an ambulance in the distance."),
(6,"It's after dark",NIGHT+YOU+" with his hand on his own door handle in the dark hallway, hesitating, flashlight in the other hand."),
(6,"She's sitting in the dark",NIGHT+RUIZ+" sitting in an armchair in a dark locked apartment, flashlight beam finding her, flushed face, confused eyes."),
(6,"You get her down",NIGHT+RUIZ+" lying on cool kitchen tiles, "+YOU+" kneeling beside her pressing wet cloths to her neck and fanning her hard with a piece of cardboard."),
(6,"You give her water",NIGHT+"Close-up of "+YOU+"'s hand holding a cup of water to "+RUIZ+"'s lips."),
(6,"When she can talk again",NIGHT+RUIZ+" sitting up wrapped in a damp towel, looking out the window at "+LAMP+", her face lit faintly by it."),
# 7 day 12
(7,"On day twelve",DAY+"Residents gathered around a portable generator in the courtyard like a campfire, phones charging on a power strip, a small fan, a cooler."),
(7,"That night, to keep it",NIGHT+"A man dragging the generator into a dark stairwell and shutting the door, exhaust smoke curling."),
(7,"A generator breathes out",NIGHT+"A stairwell slowly filling with faint invisible-looking grey haze, the generator running at the bottom, eerie stillness."),
(7,"You run down",NIGHT+YOU+" with a wet cloth over his face kicking open a stairwell door, flashlight beam cutting through haze."),
(7,"Then you see who's",NIGHT+KIDS+" slumped drowsy on the landing, the little boy's eyes half closed."),
(7,"You get them out",NIGHT+YOU+" kneeling in the courtyard holding "+KIDS+" who are crying, fresh night air, other residents rushing over."),
(7,"The generator goes back outside",NIGHT+"The generator chained to a pipe in the middle of the courtyard far from all windows, exhaust pointed away."),
(7,"And that night, you knock",NIGHT+YOU+" at "+DEV+"'s boarded door holding out two water bottles, Dev looking at the bottles and then at him, understanding."),
(7,"Tonight there's a chair",NIGHT+LAMP+" with a wooden chair now turned to face the viewer's building, empty, the lamp beside it."),
# 8 day 16
(8,"On day sixteen",DAY+YOU+" sitting on stairwell steps holding his head, dizzy, an empty cup rolled beside him."),
(8,"That's the mistake",DAY+"Close-up of "+YOU+" drinking a full glass of water slowly, eyes closed."),
(8,"So you sit on the floor",DAY+"A handwritten tally of gallons on a kitchen wall in marker, numbers falling, "+YOU+" looking at it (numbers stylized, not readable)."),
(8,"The tank on the back",DAY+YOU+" lifting the porcelain lid off a toilet tank in an empty apartment, clear water inside, a pot ready."),
(8,"Then you look at the sky",DAY+"From a balcony: a flat white hot sky with a thin dark storm line on the western horizon."),
(8,"So you build",DAY+YOU+" tying a shower curtain across a balcony railing as a sloped funnel into a bucket, pots lined up under a drainpipe."),
(8,"A clean bedsheet",DAY+"Close-up of a clean bedsheet stretched over a big bucket as a filter, tied with string."),
(8,"At nine o'clock, the window comes on",NIGHT+LAMP+" flickering, dimmer and more yellow than before."),
# 9 day 19
(9,"On day nineteen",DAY+"Overhead view of the bathtub almost empty, a thin layer of water at the bottom."),
(9,"A can with a bulging lid",DAY+"Close-up of a dented food can with a visibly swollen domed lid being dropped into a trash bag."),
(9,"Then, after dark",NIGHT+"A sickly green storm sky rolling over the rooftops, lightning in the distance, laundry whipping on lines."),
(9,"The storm comes in sideways",NIGHT+"Heavy sideways rain, "+YOU+" drenched on the balcony as the shower curtain funnel roars water into the bucket, "+RUIZ+" in the doorway handing out empty pots."),
(9,"You strain it",NIGHT+"A pot of rainwater boiling on the small camping stove, steam rising, rain on the window behind."),
(9,"You stand in the rain",NIGHT+YOU+" standing in the rain on the balcony, face up, eyes closed, shivering, relief."),
(9,"At nine o'clock, across",NIGHT+"Rain-streaked view across the courtyard: the fifth-floor window completely dark for the first time, all windows black."),
# 10 day 25
(10,"For six nights",NIGHT+"Wide shot of the dark courtyard, every window black, "+YOU+" watching from his window."),
(10,"Then, on day twenty five",NIGHT+LAMP+" glowing weak, yellow and failing."),
(10,"The fifth floor is quiet",NIGHT+YOU+" pushing open an unlocked apartment door, flashlight beam revealing dust on every surface."),
(10,"The lamp stands",NIGHT+"Inside the empty fifth-floor apartment: the lamp by the window next to the wooden chair, dust in the flashlight beam."),
(10,"You follow its cord",NIGHT+"Close-up following a lamp cord across a dusty floor to a small plug-in timer and a camping battery pack, a small solar panel taped to the window glass."),
(10,"Under the battery",NIGHT+"Close-up of a folded handwritten note under the battery pack, shaky handwriting, flashlight on it (handwriting illegible)."),
(10,"You bring her the note",NIGHT+RUIZ+" holding the note in both hands by candlelight, eyes wet, "+YOU+" beside her."),
(10,"You don't tell her",NIGHT+"Close-up of a small paper receipt inside a cardboard box in the empty apartment, flashlight beam on it (text unreadable)."),
# 11 day 30
(11,"On day thirty",NIGHT+"The kitchen in darkness, then the fridge light flickering on, "+YOU+" turning toward it."),
(11,"Then every window",NIGHT+"Wide shot of "+BLD+" with every window suddenly lit, people cheering on balconies, "+KIDS+" banging pots."),
(11,"Fourteen gallons",NIGHT+"The bathtub with a little water left, the plug still in, "+YOU+"'s hand resting on the tub edge."),
(11,"At nine o'clock, every window",NIGHT+"The courtyard fully lit, every window bright except one dark window on the fifth floor."),
(11,"And above you",NIGHT+"Looking up from the courtyard: on the seventh floor, the same lamp now glowing in "+RUIZ+"'s window, her silhouette beside it."),
(11,"Then off",NIGHT+"The seventh-floor window going dark, the lit building below, a quiet still night sky."),
]
def alone(p):
    others=any(k in p for k in ['Dev','Ruiz','children','Neighbors','neighbors','Residents','people','woman','man dragging','owner','operator','drivers'])
    if others: return p
    if 'the narrator' in p: return p+" He is alone, no other people in the scene."
    if 'hand' in p or 'thumbs' in p: return p+" Only his hands are visible, no other people."
    return p+" No people in the scene."
out=[dict(n=i+1,ch=c,anchor=a,prompt=S+alone(p),chars=any(k in p for k in ['Dev','Ruiz','children'])) for i,(c,a,p) in enumerate(T)]
json.dump(out,open(__file__.replace('shots.py','shots.json'),'w'),indent=1)
print(len(out))
