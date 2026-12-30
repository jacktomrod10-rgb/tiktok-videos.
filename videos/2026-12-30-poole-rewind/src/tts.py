"""Narration for the Poole rewind video. python3 -I tts.py <out_dir>"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
from studio import kit
kit.MODEL_DIR = os.path.expanduser("~/.cache/kokoro")
LINES = [
 "This harbour is hiding an oil field.",
 "There are more than twenty oil wells on that island, tucked behind the trees.",
 "And the water around it averages just forty-eight centimetres deep.",
 "Because in the last ice age, this was a frozen river valley. Then the ice melted, and the sea poured in.",
 "Around three hundred B C, people crossed it in a ten-metre boat, carved from a single oak.",
 "In fourteen-oh-five, French and Spanish ships attacked Poole, because a local pirate, Harry Pay, kept raiding them.",
 "His reply? He's said to have sailed home with a hundred and twenty captured ships.",
 "Then Newfoundland cod made Poole rich.",
 "And in seventeen forty-seven, smugglers broke into the Custom House, to steal back their own tea.",
 "In the eighteen nineties, this empty sandbank reportedly sold for two hundred pounds. Remember that.",
 "In nineteen-oh-seven, twenty boys camped on Brownsea Island, and that's how the Scouts began.",
 "In the war, flying boats used the harbour as a runway, and over three hundred vessels left here for D-Day.",
 "And that two hundred pound sandbank? In twenty twenty-three, one bungalow there sold for thirteen and a half million.",
 "Which town should we rewind next? Tell me in the comments, and follow for more everyday genius.",
]
if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    holds = {0: .15, 3: .35, 6: .45, 8: .25, 9: .2, 11: .35, 12: .35}
    t = kit.synth_lines(LINES, out, gap=0.26, lead=0.25, holds=holds)
    for l in t["lines"]: print(f'{l["start"]:6.2f} {l["dur"]:5.2f}  {l["phonemes"]}')
    print("TOTAL", t["total"])
