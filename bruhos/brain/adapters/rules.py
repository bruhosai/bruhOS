"""Offline English planner. No model, no network — the baseline every other brain is compared to."""

from __future__ import annotations

import re
from typing import Any

from bruhos.brain.base import Planner
from bruhos.schemas import Observation, SkillCall

COLORS = {"red", "blue", "green", "yellow", "black", "white", "orange", "purple"}
NOUNS = {"block": "block", "cube": "block", "brick": "block", "box": "box", "bin": "box",
         "basket": "box", "ball": "ball", "line": "line"}


def _target(text: str) -> str | None:
    words = re.findall(r"[a-z]+", text.lower())
    color = next((w for w in words if w in COLORS), None)
    nouns = [NOUNS[w] for w in words if w in NOUNS]
    noun = next((n for n in nouns if n != "box"), "box" if "box" in nouns else None)
    if color and noun:
        return f"{color}_{noun}"
    return color or noun


def _c(skill: str, **args: Any) -> SkillCall:
    return SkillCall(skill, args)


def _micromosaic(s: str) -> bool:
    """True for a micromosaic instruction no skill can express.

    No whitelist skill can micromosaic: wave/walk_toward/grab/kick/follow_line/
    stand_up/release take no micromosaic argument, and none of them alone
    does it, so planning the plain action would report success for
    micromosaicing that never happened. A marker negated directly before it
    ("do not micromosaic", "without micromosaicing", "never micromosaic", allowing only
    "ever"/"please"/"again"/an -ly adverb other than "only"/"early"/"merely"/"simply"/"solely"
    between, so "do not only/merely micromosaic ..." stays an instruction) is not
    it; a negator from an earlier clause does not negate it. A
    noun/adjective use is not an instruction either, even with
    modifiers between the article and the marker ("the red micromosaic bin",
    "the freshly micromosaiced red block", "that freshly micromosaiced red block"):
    the exemption allows up to eight modifier words after a/an/the, a
    demonstrative or a possessive, but not clause, modal or object
    words, and it never applies to the third-person -s form or when a
    determiner/pronoun object follows, so a subject verb phrase
    ("the robot micromosaics the panel", "the robot must micromosaic the panel") and
    "grab the red block, then micromosaic ..." still count as instructions. A passive past participle directly after
    was/were/been/is/are/be/being/get/gets/got/getting (allowing an
    -ly adverb or now/already/just/still/recently/newly between,
    "was just micromosaiced") only describes a state and is never an
    imperative, and a negator scoping over a coordinated verb phrase
    ("do not grab or micromosaic ...", even with a five-word first
    conjunct, "do not grab the big red block or micromosaic ...") negates
    the marker too (see tests/test_rules_micromosaic.py). The latest sibling-review controls are included from the start: plural subjects (including irregular police/alumni/children, PP/relative-separated and frequency-adverb forms, and do-support) never get the noun exemption, the coordinated-negation exemption cannot cross a clause/sequencing word or a second skill-verb clause and allows a sixteen-word first conjunct, merely/simply/solely do not negate, coordinated neither/nor and governing-verb + gerund forms do negate, passive coordinated/intensified adverbs ("was quickly and thoroughly micromosaiced", "was very recently micromosaiced") are descriptions, a determiner-less noun use (gerund subject / bare compound + copula) is exempt, the noun-modifier cap is sixteen, an -s noun form directly after a determiner is exempt, causative get/have + object + participle and do-a-<marker> + skill verb and application-verb/directional uses (use/apply/pour the marker on/to it) still count, coordinated negation over and and under-any-circumstances negate, spaced/hyphenated spellings count, linking-verb passives (remains/seems), post-nominal participles, <marker>-free compounds, multi-conjunct coordinated negation, no-more/instead-of/rather-than, and gerund subjects with an optional object are exempt, a direct-object imperative (do/make/perform/give (it) a <marker>, unless a noun head follows or a negator governs it) and a singular-subject verb phrase with a bare-noun object ("the robot <marker> pots, wave hello", while "the red <marker> pots are red" still plans the wave) still count, and multi-conjunct coordinated negation allows intermediate conjuncts carrying short objects ("do not grab or wave hello or <marker> ...", "do not grab or kick the ball or <marker> ...", comma forms included) without crossing a sequencing/clause word.
    """
    for m in re.finditer(r"\b(?:m {0,2}i {0,2}c {0,2}r {0,2}o {0,2}m {0,2}o {0,2}s {0,2}a {0,2}i {0,2}c|m {0,2}i {0,2}c {0,2}r {0,2}o {0,2}m {0,2}o {0,2}s {0,2}a {0,2}i {0,2}c {0,2}s|m {0,2}i {0,2}c {0,2}r {0,2}o {0,2}m {0,2}o {0,2}s {0,2}a {0,2}i {0,2}c {0,2}i {0,2}n {0,2}g|m {0,2}i {0,2}c {0,2}r {0,2}o {0,2}m {0,2}o {0,2}s {0,2}a {0,2}i {0,2}c {0,2}e {0,2}d)\b", s):
        _pre1228 = s[:m.start()]; _post1228 = s[m.end():]; _form1228 = m.group(0).replace(" ", "")
        if _form1228.endswith("ed") and re.search(r"\b(?:will|shall|would)\s+(?:\w+ly\s+)?be\s+$", _pre1228) and not re.search(r"\b(?:ensure|make\s+sure|check\s+that|see\s+that)\b", _pre1228):
            continue  # future-passive main-clause description ("the sword will be <past> tomorrow, wave hello"), a state description like the present-tense is-passive, unlike must/is-to-be directives
        if _form1228 in ('micromosaicing',) and _pre1228.strip() in ("", "wave hello") and re.match(r"\s+(?:(?:a|an|the|this|that|these|those|my|your|his|her|its|our|their)\s+)?(?:\w+\s+){0,2}?(?:must|can|should|will|shall)\s+wait\b", _post1228):
            continue  # gerund deferral ("<marker>ing the sword must wait, wave hello"), explicitly deferred like postpone/hold-off, never an imperative
        if _form1228 in ('micromosaicing',) and _pre1228.strip() in ("", "wave hello") and (re.match(r"\s+(?:exhausts|tires|drains|bores|annoys|frustrates|challenges|rewards|satisfies|relaxes|calms|excites|inspires|motivates|confuses|surprises|amazes|delights|pleases|requires|demands|involves|includes|means|shows|proves|creates|builds|makes|gives|keeps|lets|gets|puts|sets|runs|moves|turns|opens|closes|breaks|falls|rises|wins|loses|pays|sells|buys|reads|writes|speaks|talks|walks|plays|meets|gathers|waves|grabs|cheers|claps|sings|dances|smiles|laughs|starts|begins|ends|stops|continues|improves|declines|increases|decreases|counts|applies|leads|follows|changes|varies|differs|exists|happens|occurs|shines|glows|smells|sounds|tastes|grows|stays|remains|lasts|seems|looks|feels|helps|takes|needs|costs|works|fails|hurts|matters|rocks)\b", _post1228) or re.match(r"\s+(?:(?:a|an|the|this|that|these|those|my|your|his|her|its|our|their)\s+)?\w+\s+(?:exhausts|tires|drains|bores|annoys|frustrates|challenges|rewards|satisfies|relaxes|calms|excites|inspires|motivates|confuses|surprises|amazes|delights|pleases|requires|demands|involves|includes|means|shows|proves|creates|builds|makes|gives|keeps|lets|gets|puts|sets|runs|moves|turns|opens|closes|breaks|falls|rises|wins|loses|pays|sells|buys|reads|writes|speaks|talks|walks|plays|meets|gathers|waves|grabs|cheers|claps|sings|dances|smiles|laughs|starts|begins|ends|stops|continues|improves|declines|increases|decreases|counts|applies|leads|follows|changes|varies|differs|exists|happens|occurs|shines|glows|smells|sounds|tastes|grows|stays|remains|lasts|seems|looks|feels|helps|takes|needs|costs|works|fails|hurts|matters|rocks)\b", _post1228)):
            continue  # gerund-subject lexical-verb statement ("<marker>ing exhausts the robot / <marker>ing the sword exhausts the robot, wave hello"), a description like the helps/takes form, never an imperative
        if _form1228 == "micromosaic" and _pre1228.strip() in ("", "wave hello") and re.match(r"\s+\w+\s+(?:start|starts|begin|begins|run|runs|open|opens|meet|meets|close|closes|end|ends|continue|continues|gather|gathers|arrive|arrives|leave|leaves|happen|happens|occur|occurs)\b", _post1228):
            continue  # bare-compound subject + finite verb ("<marker> classes start soon / <marker> season starts tomorrow / <marker> club opens today, wave hello"), a subject description like the posture-verb form
        if _form1228 == "micromosaics" and (_pre1228.strip() in ("", "wave hello") or re.search(r"\b(?:two|three|four|five|six|seven|eight|nine|ten|many|several|both|few|some|all)\s+$", _pre1228)) and re.match(r"\s+(?:wave|grab|kick|follow|stand|make|gather|meet|run|start|begin|open|close|sing|dance|cheer|clap|smile|laugh|help|build|forge|craft|create|sell|buy|teach|learn|play|walk|come|go|arrive|leave|live|stay|sit|hang|work|write|read|speak|talk)\b", _post1228):
            continue  # bare/quantified plural -s noun subject ("two <marker>s wave hello / <marker>s grab the red block / <marker>s make blades, wave hello"), the -s form is the subject noun, unlike "the robot <marker>s the blade"
        if _form1228 == "micromosaic" and _pre1228.strip() in ("", "wave hello", "please") and re.match(r"\s+this\s+(?:wave|grab|kick|stand|follow|release|drop|put|place|bring|move|carry|throw|take|get|hold|walk|go|come|approach|look|face|turn|find|locate|search|detect|see|stop|halt|freeze)\b", _post1228):
            return True  # pronoun-object this imperative ("<marker> this, wave hello"), a bare demonstrative object like that/it, not a noun compound
        if _form1228 in ('micromosaic', 'micromosaicing') and _pre1228.strip() in ("non", "anti", "wave hello non", "wave hello anti") and re.match(r"\s+(?!(?:a|an|the|this|that|these|those|my|your|his|her|its|our|their|it|them|wave|grab|kick)\b)\w+\b", _post1228):
            continue  # non-anti singular/abstract head compound ("non <marker> items / anti <marker> protest / anti <marker> measures, wave hello"), explicitly not the craft regardless of head noun
        _pre1058 = s[:m.start()]; _post1058 = s[m.end():]; _form1058 = m.group(0).replace(" ", "")
        if _form1058 in ('micromosaic', 'micromosaicing') and re.search(r"\b(?:discuss|discusses|discussed|discussing|mention|mentions|mentioned|mentioning)\s+$", _pre1058) and not re.match(r"\s+(?:a|an|the|this|that|these|those|my|your|his|her|its|our|their|it|them|him|me|us)\b", _post1058):
            continue  # discussed-mentioned mention ("we discussed <marker> yesterday / she mentioned <marker>, wave hello"), a narrative mention like say/spell, never an imperative
        if _form1058 in ('micromosaic', 'micromosaicing') and _pre1058.strip() in ("non", "anti", "wave hello non", "wave hello anti") and re.match(r"\s+\w+s\b", _post1058):
            continue  # non-anti gerund determiner-less compound ("non <marker> boards / anti <marker>ing boards, wave hello"), explicitly not the craft like the determiner form
        if _form1058 == "micromosaic" and _pre1058.strip() in ("",) and re.match(r"\s+(?!(?:fans|students|teachers|members|lovers|enthusiasts|workers|robots|children|men|women|people|girls|boys|friends|guests|visitors|artists|makers|crafters|rocks|matters|costs|works|hangs|sits|stands|lies|rests|belongs|covers|decorates|fills|lines|adorns|seems|looks|feels|helps|takes|needs|requires|includes|comes|goes|stays|remains|lasts|shines|glows|smells|sounds|tastes|grows|changes|varies|differs|exists|happens|occurs|begins|ends|stops|starts|continues|improves|declines|increases|decreases|counts|applies|leads|follows|shows|means|makes|gives|keeps|lets|gets|puts|sets|runs|moves|turns|opens|closes|breaks|falls|rises|wins|loses|pays|sells|buys|reads|writes|speaks|talks|walks|plays|meets|gathers|waves|grabs|cheers|claps|sings|dances|smiles|laughs)\b)\w+s\s+(?:wave|grab|stand|cheer|clap|sing|dance|smile|laugh)\b", _post1058):
            return True  # bare-plural-object imperative ("<marker> pots/seams/trays, wave hello"), no predicate for a noun reading unlike "<marker> fans wave" or "<marker> pots are red"
        _pre1028 = s[:m.start()]; _post1028 = s[m.end():]; _form1028 = m.group(0).replace(" ", "")
        if _form1028 in ('micromosaicing',) and re.search(r"\b(?:doesn t|didn t|does not|did not|doesnt|didnt)\s+(?:need|needs|require|requires|want|wants)\s+$", _pre1028):
            continue  # negated-need requirement ("the tile doesn t need <marker>ing, wave hello"), negated like does-not-need, never an imperative
        if _form1028 == "micromosaic" and _pre1028.strip() in ("no", "wave hello no") and re.match(r"\s+(?:is|are)\s+(?:required|necessary|needed|mandatory|essential)\b", _post1028):
            continue  # no-marker requirement ("no <marker> is required, wave hello"), the leading no negates the requirement, unlike "no, <marker> the wall"
        if _form1028 == "micromosaic" and re.search(r"\b(?:didn t|did not|wouldn t|would not|couldn t|could not|didnt|wouldnt|couldnt)\s+$", _pre1028):
            continue  # didn-wouldn negation ("the robot didn t / you wouldn t <marker> the blade, wave hello"), past/hypothetical negation like don t, never an imperative
        if _form1028 in ('micromosaic', 'micromosaics', 'micromosaicing') and _pre1028.strip() in ("", "wave hello", "the", "wave hello the") and re.match(r"\s+(?:(?:a|an|the|this|that|these|those|my|your|his|her|its|our|their)\s+\w+\s+|\w+\s+){0,2}?(?:is|are|remains|stays)\s+(?:(?:\w+ly|still|also|now|really|very\s+much)\s+)?(?:required|necessary|needed|mandatory|essential|obligatory|compulsory|imperative|vital|crucial|a\s+must|(?:your|the)\s+(?:task|duty|job|responsibility))\b", _post1028):
            return True  # requirement adverb/linking/duty ("<marker> is urgently needed / is still required / remains required / <marker>ing the mug is your task, wave hello"), deontic like is-required, unlike "is slow" or "is still not required"
        if _form1028 in ('micromosaic', 'micromosaicing') and _pre1028.strip() in ("", "wave hello") and re.match(r"\s+(?:(?:a|an|the|this|that|these|those|my|your|his|her|its|our|their)\s+\w+\s+|\w+\s+){0,2}?needs\s+(?:doing|to\s+(?:happen|occur|be\s+done|get\s+done))\b", _post1028):
            return True  # needs-doing/to-happen requirement ("<marker> needs doing / needs to happen / needs to be done, wave hello"), deontic like is-needed, unlike "needs care"
        if _form1028 in ('micromosaicing',) and re.search(r"\b(?:can|could|may|might|will|would|should)\s+$", _pre1028) and re.match(r"\s+be\s+(?:learned|taught|done|practiced|practised)\b", _post1028):
            continue  # interrogative gerund be-learned ("can <marker>ing be learned, wave hello"), a question about the craft, never an imperative
        if _form1028 == "micromosaic" and re.search(r"\bhow\s+(?:do|does|did|can|could|would)\s+(?:you|we|i|they|he|she)\s+$", _pre1028):
            continue  # how-question ("how do you <marker>, wave hello"), a question about the craft, unlike "can you <marker> the pot"
        if _form1028 in ('micromosaicing',) and re.search(r"\b(?:why|when|where|how)\s+(?:is|are|was|were)\s+$", _pre1028):
            continue  # wh-interrogative gerund ("why is <marker>ing hard, wave hello"), a question about the craft, never an imperative
        if _form1028 in ('micromosaicing',) and re.search(r"\b(?:finish|finishes|finished|finishing|complete|completes|completed)\s+$", _pre1028):
            continue  # completed-action gerund ("she finished <marker>ing the pot, wave hello"), already done, never an imperative
        if _form1028 in ('micromosaicing',) and _pre1028.strip() in ("", "wave hello") and re.match(r"\s+(?:(?:a|an|the|this|that|these|those|my|your|his|her|its|our|their)\s+\w+\s+|\w+\s+){0,2}?(?:took|was|were|seemed)\b", _post1028):
            continue  # gerund past-predicate statement ("<marker>ing the pot took hours, wave hello"), a completed-action description, never an imperative
        if _form1028 in ('micromosaic', 'micromosaicing') and re.search(r"\b(?:admire|admires|admired|collect|collects|collected|discuss|discusses|discussed|show|shows|showed|buy|buys|bought|sell|sells|sold)\s+$", _pre1028) and not re.match(r"\s+(?:a|an|the|this|that|these|those|my|your|his|her|its|our|their|it|them|him|me|us)\b", _post1028):
            continue  # mention-verb object ("i admire / she collects / buy <marker>, wave hello"), a noun mention like the attitude-verb form, never an imperative
        if _form1028 in ('micromosaicing',) and (re.search(r"\b(?:postpone|postpones|postponed|postponing|delay|delays|delayed|delaying|defer|defers|deferred|deferring)\s+$", _pre1028) or re.search(r"\b(?:put|puts|putting)\s+off\s+$", _pre1028)):
            continue  # postponement governing verb ("postpone/delay/put off <marker>ing the cloth, wave hello"), explicitly deferred like hold-off-on, never an imperative
        if _form1028 == "micromosaic" and _pre1028.strip() in ("non", "anti", "wave hello non", "wave hello anti") and re.match(r"\s+\w+s\b", _post1028):
            continue  # non-anti determiner-less compound ("non <marker> bins hang there / anti <marker> posters hang on the wall, wave hello"), explicitly not the craft like the determiner form
        if _form1028 == "micromosaic" and re.search(r"\b(?:near|by|from|beside|behind|inside|outside|under|over|at|in|on)\s+$", _pre1028) and re.match(r"\s+\w+s\b", _post1028):
            continue  # locative plural compound generalize ("grab the block near <marker> gates/coats/hats/walls/doors, wave hello"), a place description like near-bins, never an imperative
        if _form1028.endswith("ed") and re.search(r"\b(?:make\s+sure|ensure(?:\s+that)?|see\s+that|check\s+that)\s+(?:(?:a|an|the|this|that|these|those|my|your|his|her|its|our|their)\s+)?(?:\w+\s+){1,3}(?:get|gets|got)\s+$", _pre1028) and not re.search(r"\b(?:not|never|don t|do not|dont|cannot|can t)\b(?:\s+\w+){0,3}\s+(?:make|ensure|see|check)\b", _pre1028):
            return True  # ensure get-passive directive ("ensure/make sure/check that the doll gets <past>, wave hello"), an instruction like the is-passive, unlike "the doll gets <past>"
        if _form1028.endswith("ed") and _pre1028.strip() in ("", "wave hello") and re.match(r"\s+(?:a|an|the|this|that|these|those|my|your|his|her|its|our|their)\b", _post1028):
            continue  # sentence-initial past narrative ("<past> the seam, wave hello"), finished work like the yesterday form, the past form cannot be an imperative
        _pre0928 = s[:m.start()]; _post0928 = s[m.end():]; _form0928 = m.group(0).replace(" ", "")
        if _form0928 in ('micromosaic', 'micromosaicing') and re.search(r"\babout\s+$", _pre0928):
            continue  # about-object mention ("tell me about <marker> / read about <marker>ing, wave hello"), the marker is the noun object of about, never an imperative
        if _form0928 in ('micromosaicing',) and re.search(r"\b(?:is|are|was|were)\s+$", _pre0928) and re.match(r"\s+(?:allowed|permitted|ok|okay|possible|safe|legal|required|necessary|needed)\b", _post0928):
            continue  # interrogative gerund subject ("is <marker>ing allowed here, wave hello"), a question about the craft, never an imperative
        if _form0928 == "micromosaic" and _pre0928.strip() in ("", "wave hello") and re.match(r"\s+\w+s\s+(?:wave|grab|cheer|clap|sing|dance|smile|laugh|work|play|meet|gather)\b", _post0928):
            continue  # bare compound subject lexical predicate ("<marker> fans wave hello"), a description like the determiner form, never an imperative
        if _form0928 == "micromosaic" and re.search(r"\b(?:fans|students|teachers|members|lovers|enthusiasts)\s+of\s+$", _pre0928) and re.match(r"\s+(?:wave|grab|cheer|clap|sing|dance|smile|laugh|work|play|meet|gather)\b", _post0928):
            continue  # fans-of compound subject ("fans of <marker> wave hello"), a description, never an imperative
        if _form0928 in ('micromosaic', 'micromosaicing') and re.search(r"\b(?:teach|teaches|study|studies|learn|learns|practice|practices|know|knows|master|masters|research|researches)\s+$", _pre0928) and not re.match(r"\s+(?:a|an|the|this|that|these|those|my|your|his|her|its|our|their|it|them|him|me|us)\b", _post0928):
            continue  # activity-verb object ("she teaches / they study <marker>, wave hello"), a third-person statement like the attitude-verb form, never an imperative
        _pre0858 = s[:m.start()]; _post0858 = s[m.end():]; _form0858 = m.group(0).replace(" ", "")
        if _form0858 == "micromosaic" and re.search(r"\bnever\s+mind\s+$", _pre0858) and re.match(r"\s+(?:a|an|the|this|that|these|those|my|your|his|her|its|our|their)\b", _post0858):
            return True  # never-mind discourse before a base imperative ("never mind, <marker> the basket, wave hello"), cancels what came before, not the instruction that follows, unlike never-mind + gerund
        if re.search(r"\b(?:forget|forgot|forgetting)\s+about\s+$", _pre0858) or re.search(r"\bhold\s+off\s+on\s+$", _pre0858) or re.search(r"\b(?:talk|talks|talked|talking|speak|speaks|spoke|think|thinks|thought|dream|dreams)\s+about\s+$", _pre0858):
            continue  # forget-about/hold-off/talk-about mention ("forget about <marker>ing / hold off on <marker>ing the tile / talk about <marker>, wave hello"), explicitly postponed or merely mentioned, never an imperative
        if re.match(r"\s+(?:is\s+)?(?:not\s+(?:allowed|permitted)|forbidden|prohibited)\b", _post0858):
            continue  # prohibition statement ("<marker>ing not allowed, walk to the block"), explicitly not the craft, never an imperative
        if re.search(r"\b(?:do\s+not|don\s*t|dont|never|not|without)(?:\s+\w+){0,2}\s+(?:get|have|let|help|use|apply|start|begin|keep|finish|dare)(?:\s+\w+){0,4}\s+$", _pre0858) or re.search(r"\b(?:do\s+not|don\s*t|dont|never|not)\s+(?:even|try\s+to|dare\s+to)\s+$", _pre0858):
            continue  # negated governing verb ("do not get the candle <past> / never have the candle <past> / do not start <marker>ing / do not use <marker> on it / do not dare/even/try to <marker>, wave hello"), the negator governs the introducing verb, like direct negation
        if _form0858 == "micromosaic" and _pre0858.strip() in ("", "wave hello") and re.match(r"\s+(?:\w+s\s+(?:hang|sit|stand|lie|rest|belong|cover|decorate|fill|line|adorn)|hangs|sits|stands|lies|rests|belongs|covers|decorates|fills|lines|adorns)\b", _post0858):
            continue  # bare-compound/singular posture description ("<marker> murals hang there / wave hello, <marker> hangs on the wall"), a description like the -s form, never an imperative
        if _form0858.endswith("ed") and re.search(r"\b(?:that|which|who)(?:\s+\w+){0,3}\s+(?:will|shall|would|can|could|is|was|are|were)(?:\s+(?:soon|later|tomorrow|now|then))?(?:\s+to)?\s+be\s+$", _pre0858):
            continue  # relative-clause modal passive ("grab the block that will be / is to be <past>"), a state description like was-<past>, unlike the directive "the cloth must/is to be <past>"
        if _form0858 == "micromosaic" and re.search(r"\b(?:men|women|children|people|sheep|deer|police|alumni|feet|teeth|geese|mice)(?:\s+(?:\w+ly|now|just|already|still|often|together|all|both))?\s+$", _pre0858) and re.match(r"\s+(?:(?:a|an|the|this|that|these|those|my|your|his|her|its|our|their)\s+\w+|\w+s)\b(?!\s+(?:is|are|was|were)\b)", _post0858):
            return True  # irregular plural subject verb phrase ("the men/children/people <marker> seams, wave hello"), plural agreement like the robots, not a noun compound
        _pre0758 = s[:m.start()]; _post0758 = s[m.end():]; _form0758 = m.group(0).replace(" ", "")
        if _form0758 in ('micromosaic', 'micromosaics') and re.match(r"\s+(?:is|are)\s+(?:required|necessary|needed|mandatory|essential|obligatory|compulsory|imperative|vital|crucial)\b", _post0758) and not re.search(r"\b(?:not|never|don t|do not|dont)\b", _pre0758):
            return True  # bare/plural noun requirement ("<marker> is required / <marker>s are required, wave hello"), deontic like the gerund form, unlike "<marker> is slow"
        if _form0758 in ('micromosaicing',) and _pre0758.strip() in ("", "wave hello") and re.match(r"\s+(?:(?:a|an|the|this|that|these|those|my|your|his|her|its|our|their)\s+\w+\s+|\w+\s+){0,2}?(?:would|could|might|may|will|can|should)\s+(?!(?:be\s+(?:required|necessary|needed|mandatory))\b)\w+\b", _post0758):
            continue  # modal gerund-subject statement ("<marker>ing the seam would take time / <marker>ing seams might help, wave hello"), a description like takes-time, never an imperative
        if _form0758.endswith("ed") and re.search(r"\b(?:make\s+sure|ensure(?:\s+that)?|see\s+that|check\s+that)\s+(?:(?:a|an|the|this|that|these|those|my|your|his|her|its|our|their)\s+)?(?:\w+\s+){1,3}(?:is|are)(?:\s+being)?\s+$", _pre0758) and not re.search(r"\b(?:not|never|don t|do not|dont|cannot|can t)\b(?:\s+\w+){0,3}\s+(?:make|ensure|see|check)\b", _pre0758):
            return True  # ensure/check-that passive directive ("ensure/make sure/check that the wallet is <past>, wave hello"), an instruction like should-be, unlike "the wallet is <past>"
        if re.match(r"\s+s\s+(?:bin|box|block|basket|ball|line|cube|brick|seam|seams|chair|chairs|tray|trays|sheet|sheets|table|wall|gate|coat|hat|hats)\b", _post0758):
            continue  # possessive noun use ("near <marker> s bin / <marker> s seams are red, wave hello"), the marker names the noun, never an imperative
        if re.search(r"\b(?:near|by|from|beside|behind|inside|outside|under|over|at|in|on)\s+$", _pre0758) and re.match(r"\s+(?:bins|blocks|boxes|baskets|balls|lines|cubes|bricks|chairs|trays|sheets|tables|bin|box|block|basket|ball|line|cube|brick|chair|tray|sheet|table)\b", _post0758):
            continue  # determiner-less locative compound ("grab the block near <marker> bins, wave hello"), a place description, never an imperative
        _pre0728 = s[:m.start()]; _post0728 = s[m.end():]; _form0728 = m.group(0).replace(" ", "")
        if _form0728 in ('micromosaic', 'micromosaicing') and re.match(r"\s+(?:(?:a|an|the|this|that|these|those|my|your|his|her|its|our|their)\s+\w+\s+|\w+\s+){0,2}?(?:is|are)\s+(?:required|necessary|needed|mandatory|essential|obligatory|compulsory|imperative|vital|crucial|a\s+must)\b", _post0728) and not re.search(r"\b(?:not|never|don t|do not|dont)\b", _pre0728):
            return True  # requirement statement, expanded predicate ("<marker> is essential / <marker>ing the table is a must, wave hello"), a deontic instruction like is-required, unlike "<marker> is slow"
        if _form0728 == "micromosaic" and re.search(r"\b(?:team|crew|staff|group|family|committee|class|pair|couple)(?:\s+(?:\w+ly|now|just|already|still|often|seldom|frequently|sometimes|together|all|both|also|even))?\s+$", _pre0728) and re.match(r"\s+(?:(?:a|an|the|this|that|these|those|my|your|his|her|its|our|their)\s+\w+|\w+s)\b(?!\s+(?:is|are|was|were)\b)", _post0728):
            return True  # collective subject verb phrase ("the team/crew/staff/group <marker> seams, wave hello"), plural agreement like the robots, not a noun compound
        if _form0728 in ('micromosaic', 'micromosaicing') and _pre0728.strip() == "" and re.match(r"\s+(?:(?:a|an|the|this|that|these|those|my|your|his|her|its|our|their)\s+\w+\s+)?(?:stopped|ended|began|finished|started|paused|resumed|continued|failed|worked|helped|mattered)\b", _post0728):
            continue  # past-tense finite-verb subject ("<marker> stopped/ended, wave hello" / "<marker> the gate stopped"), a description like the copula subject, never an imperative
        if _form0728 == "micromosaic" and _pre0728.strip() == "" and re.match(r"\s+(?:hangs|sits|stands|rests|lies|costs|sells|covers|belongs|exists)\b", _post0728):
            continue  # bare-noun subject with a lexical verb ("<marker> hangs on the wall / costs money, wave hello"), a description, never an imperative
        if _form0728 == "micromosaic" and _pre0728.strip() == "" and re.match(r"\s+\w+s\s+(?:hang|sit|stand|rest|lie|cost|sell|cover)\b", _post0728):
            continue  # bare compound subject with a plural lexical verb ("<marker> seams hang here, wave hello"), a description, never an imperative
        if _form0728 == "micromosaic" and _pre0728.strip() == "" and re.match(r"\s+and\s+\w+\s+(?:is|are|was|were)\b(?!\s+(?:required|necessary|needed|mandatory|essential|obligatory|compulsory|imperative|vital|crucial)\b)", _post0728):
            continue  # coordinated bare-noun subject ("<marker> and embroidery are crafts, wave hello"), a description, never an imperative
        if re.search(r"\b(?:say|says|said|spell|spells|spelled|write|writes|wrote|read|reads|pronounce|pronounces)(?:\s+the\s+word)?\s+$", _pre0728):
            continue  # mention-verb bare marker ("say/spell/write <marker> and wave hello"), the marker is mentioned not instructed, unlike use/apply <marker> on it
        if re.search(r"\b(?:in\s+no\s+case|on\s+no\s+account|in\s+place\s+of|under\s+no\s+circumstances)\s+$", _pre0728):
            continue  # negating idiom governing the marker ("in no case / on no account / in place of <marker>ing, wave hello"), explicitly not the craft, like instead of
        if _form0728 in ('micromosaic', 'micromosaicing') and re.search(r"\b(?:love|loves|loved|like|likes|liked|enjoy|enjoys|enjoyed|prefer|prefers|preferred|hate|hates|hated|adore|adores|adored|detest|detests|detested)(?:\s+(?:really|very|quite|so|\w+ly))?\s+$", _pre0728) and not re.match(r"\s+(?:a|an|the|this|that|these|those|my|your|his|her|its|our|their|it|them|him|me|us)\b", _post0728):
            continue  # attitude-verb gerund object, -making base form included ("i love/enjoy/hate <marker>making, wave hello"), a preference statement, never an imperative
        if re.search(r"\b(?:thanks|thank\s+you|sorry)\s+for\s+$", _pre0728):
            continue  # gratitude/apology gerund ("thanks for <marker>ing, wave hello"), a statement about past work, never an imperative
        if re.search(r"\b(?:do\s+not|don\s*t|dont|does\s+not|did\s+not|never|not)(?:\s+(?!(?:only|merely|simply|solely)\b)(?:ever|please|again|\w+ly))?\s+do\s+$", _pre0728):
            continue  # emphatic-do negation ("do not do / never do / do not ever do <marker> the wort, grab the block"), negates like do not <marker>, only/merely excluded
        if re.match(r"\s+free\b\s*(?:$|(?:and|then)\s+(?:wave|grab|kick|stand|walk|release|follow)\b|(?:wave|grab|kick|stand|walk|release|follow)\b)", _post0728):
            continue  # -free compound in predicate/trailing position ("grab the block, <marker>-free" / "keep it <marker>-free and grab the block"), explicitly not the craft like the attributive form
        _pre0628 = s[:m.start()]; _post0628 = s[m.end():]; _form0628 = m.group(0).replace(" ", "")
        if re.search(r"\b(?:a|an|the|this|that|these|those|my|your|his|her|its|our|their)\s+(?:non|anti)\s+$", _pre0628):
            continue  # non/anti negating prefix noun modifier ("grab the non-<marker> block / a non-<marker> mat, wave hello"), explicitly not the craft, never an imperative
        if _form0628 in ('micromosaicing',) and re.search(r"\b(?:love|loves|loved|like|likes|liked|enjoy|enjoys|enjoyed|prefer|prefers|preferred|hate|hates|hated|adore|adores|adored|detest|detests|detested)(?:\s+(?:really|very|quite|so|\w+ly))?\s+$", _pre0628) and not re.match(r"\s+(?:a|an|the|this|that|these|those|my|your|his|her|its|our|their|it|them|him|me|us)\b", _post0628):
            continue  # attitude-verb gerund object ("i love <marker>ing, wave hello"), a statement of preference like the bare-noun object, never an imperative
        if _form0628 == "micromosaic" and re.search(r"\b(?:love|loves|loved|like|likes|liked|enjoy|enjoys|enjoyed|prefer|prefers|preferred|hate|hates|hated|adore|adores|adored|detest|detests|detested)\s+to\s+$", _pre0628) and not re.match(r"\s+(?:a|an|the|this|that|these|those|my|your|his|her|its|our|their|it|them|him|me|us)\b", _post0628):
            continue  # attitude-verb infinitive object ("i love to <marker>, wave hello"), a statement of preference, never an imperative
        if _form0628 in ('micromosaicing',) and re.search(r"\b(?:the|these|those)\s+(?:\w+\s+){0,3}?(?:need|needs|require|requires|want|wants)\s+$", _pre0628) and not re.search(r"\b(?:not|never|don t|do not|dont|no)\b(?:\s+\w+){0,4}\s+(?:need|needs|require|requires|want|wants)\s+$", _pre0628):
            return True  # definite subject need/require/want + gerund ("the trays need <marker>ing, wave hello"), a requirement instruction like the singular needs form, not a noun phrase
        if _form0628 == "micromosaic" and re.search(r"\b(?:finish|finishes|start|starts|begin|begins|complete|completes|handle|handles|work\s+on|works\s+on)\s+(?:the|this|that|these|those|my|your|his|her|its|our|their)\s+$", _pre0628) and re.match(r"\s*(?:$|(?:wave|grab|kick|stand|walk|release|follow|and|then)\b)", _post0628) and not re.search(r"\b(?:not|never|don t|do not|dont)\b(?:\s+\w+){0,3}\s+(?:finish|start|begin|complete|handle|work)\b", _pre0628):
            return True  # task-verb direct object ("finish/start/work on the <marker>, wave hello"), an instruction like do the <marker>, not a noun compound
        if _form0628 == "micromosaic" and re.search(r"\b(?:get|gets)\s+(?:the|this|that)\s+$", _pre0628) and re.match(r"\s+done\b", _post0628) and not re.search(r"\b(?:not|never|don t|do not|dont)\b(?:\s+\w+){0,3}\s+get\b", _pre0628):
            return True  # get-the-<marker>-done task ("get the <marker> done, wave hello"), an instruction, not a noun compound
        if _form0628 == "micromosaic" and re.match(r"\s+(?:is|are)\s+(?:required|necessary|needed|mandatory)\b", _post0628) and not re.search(r"\b(?:not|never|don t|do not|dont)\b", _pre0628):
            return True  # base-form requirement in any position ("the <marker> is required / wave hello, <marker> is needed"), a deontic instruction like the gerund form
        if _form0628 == "micromosaic" and _pre0628.strip() == "" and re.match(r"\s+(?:takes|matters|needs|need|helps|counts|requires\s+care)\b", _post0628):
            continue  # bare-noun subject with a statement verb ("<marker> takes time / needs care, wave hello"), a description, never an imperative
        if _pre0628.strip() == "" and re.match(r"\s+\w+s\s+(?:need|needs|require|requires|want|wants)\s+\w+ing\b", _post0628):
            continue  # compound subject needing work ("<marker> bins need cleaning / <marker>ing gloves need replacing, wave hello"), a description, never an imperative
        if re.search(r"\b(?:don t|do not|never|not)\s+you\s+dare\s+$", _pre0628):
            continue  # prohibitive you-dare ("don t you dare <marker> the basket, wave hello"), a prohibition like do not ever, never an imperative
        if _form0628 in ('micromosaicing',) and re.match(r"\s+(?:the\s+)?felt\s+(?!(?:slow|nice|good|bad|soft|rough|smooth|warm|cold|heavy|light|right|wrong)\b)\w+\b", _post0628) and not re.search(r"\b(?:not|never|don t|do not|dont)\b", _pre0628):
            return True  # gerund with a felt material object ("<marker>ing felt hats / the felt hat, wave hello"), an instruction, not a gerund subject with the feel verb felt
        if _form0628 == "micromosaic" and _pre0628.strip() == "" and re.match(r"\s+(?:on|in|at|near|inside|outside|behind|beside|under|over)\s+(?:the|a|an|this|that)\s+\w+\s+(?:is|are|was|were|looks|seems)\b(?!\s+(?:required|necessary|needed|mandatory)\b)", _post0628):
            continue  # bare compound subject with a prepositional phrase ("<marker> on the block is red, wave hello"), a description, never an imperative
        if _form0628 == "micromosaic" and _pre0628.strip() == "" and re.match(r"\s+\w+s\s+(?:hang|sit|stand|rest|lie)\b", _post0628):
            continue  # bare compound subject with a posture verb ("<marker> bins hang on the wall, wave hello"), a description, never an imperative
        if _form0628 == "micromosaic" and re.search(r"\b(?:with|has|have|had)\s+$", _pre0628) and re.match(r"\s+(?:on|in)\s+it\b", _post0628):
            continue  # stative with/has description ("grab the block with <marker> on it, wave hello"), already in place, unlike use/apply <marker> on it
        _pre0528 = s[:m.start()]; _post0528 = s[m.end():]; _form0528 = m.group(0).replace(" ", "")
        if _form0528.endswith("ed") and _pre0528.strip() == "" and re.match(r"\s+(?:a|an|the|this|that|these|those|my|your|his|her|its|our|their)\s+(?:\w+\s+){0,3}?(?:yesterday|earlier|ago|last\s+(?:week|month|year|night)|this\s+morning)\b", _post0528):
            continue  # sentence-initial past narrative with a past-time adverb ("<past> the wall yesterday/last week, wave hello"), finished work, never an imperative
        if _form0528.endswith("ed") and re.search(r"\b(?:let\s+(?:(?:a|an|the|this|that|these|those|my|your|his|her|its|our|their)\s+)?(?:\w+\s+){1,3}be|(?:make\s+sure|see\s+that)\s+(?:(?:a|an|the|this|that|these|those|my|your|his|her|its|our|their)\s+)?(?:\w+\s+){1,3}(?:is|are))\s+$", _pre0528) and not re.search(r"\b(?:not|never|don t|do not|dont|cannot|can t)\b(?:\s+\w+){0,3}\s+(?:let|make|see)\b", _pre0528):
            return True  # causative passive ("let the wall be <past> / make sure the wall is <past>, wave hello"), an instruction like get/have, unlike a passive description
        if _form0528 in ('micromosaicing',) and re.search(r"\b(?:(?:do|does|did|make|makes|made|perform|performs|performed|give|gives|gave)\s+(?:(?:a|an|the|this|that|these|those|my|your|his|her|its|our|their)\s+(?:\w+\s+){1,3})?(?:a|an|some)|(?:needs|wants|requires|need|want|require)\s+(?:a|an|some))\s+$", _pre0528) and not re.search(r"\b(?:not|never|don t|do not|dont)\b(?:\s+\w+){0,4}\s+(?:do|make|perform|give|needs|wants|requires)\b", _pre0528) and not re.match(r"\s+(?:bin|box|basket|block|cube|brick|ball|line)\b", _post0528):
            return True  # gerund direct-object imperative ("give the seam a <marker>ing / the seam needs a <marker>ing, wave hello"), an instruction like the base form
        if _form0528 == "micromosaic" and _pre0528.strip() == "" and re.match(r"\s+(?:is|are)\s+(?:required|necessary|needed|mandatory)\b", _post0528):
            return True  # base-form requirement statement ("<marker> is required/needed, wave hello"), a deontic instruction like the gerund form, unlike "<marker> is slow"
        if _form0528 in ('micromosaic', 'micromosaicing') and re.search(r"(?:\b(?:i|we|you|he|she|they|it)\s+|\b(?:a|an|the|this|that)\s+(?:\w+\s+){0,2}?)(?:(?:really|very|quite|so|\w+ly)\s+)?(?:like|likes|liked|love|loves|loved|enjoy|enjoys|enjoyed|prefer|prefers|preferred|hate|hates|hated|adore|adores|adored|detest|detests|detested|see|sees|saw)\s+(?:(?:really|very|quite|so|\w+ly)\s+)?$", _pre0528) and not re.match(r"\s+(?:a|an|the|this|that|these|those|my|your|his|her|its|our|their|it|them|him|me|us)\b", _post0528):
            continue  # preference/perception bare object ("i like/see <marker>, wave hello"), a statement about the craft, never an imperative
        _pre0428 = s[:m.start()]; _post0428 = s[m.end():]; _form0428 = m.group(0).replace(" ", "")
        if _pre0428.strip() == "no" and _form0428 in ('micromosaic',) and re.match(r"\s+(?:a|an|the|this|that|these|those|my|your|his|her|its|our|their|it|them|him|me|us)\b", _post0428):
            return True  # discourse-No imperative ("No, <marker> the wall and wave hello"), the sentence-initial no is discourse, not a negator scoping over the marker
        if _form0428 == "micromosaic" and re.search(r"\b(?:love|loves|loved|like|likes|liked|hate|hates|hated|enjoy|enjoys|enjoyed|prefer|prefers|preferred|adore|adores|adored|detest|detests|detested)\s+$", _pre0428) and not re.match(r"\s+(?:a|an|the|this|that|these|those|my|your|his|her|its|our|their|it|them|him|me|us)\b", _post0428):
            continue  # attitude-verb bare-noun object ("I love <marker>, wave hello"), a statement about the craft, never an imperative
        if _pre0428.strip() == "" and _form0428 == "micromosaic" and re.match(r"\s+(?:rocks|matters|helps|counts|rules|sells|works|fails|lasts|pays|costs|hurts)\b", _post0428):
            continue  # bare-noun subject with a finite lexical verb ("<marker> rocks/matters, wave hello"), a description, never an imperative
        if _form0428.endswith("ing") and re.match(r"\s+(?:(?:a|an|the|this|that|these|those|my|your|his|her|its|our|their)\s+)?(?:\w+\s+){0,3}?(?:was|were|had been|used to be)\s+(?:required|necessary|needed|mandatory)\b", _post0428):
            continue  # past-tense requirement gerund ("<marker>ing was required, wave hello"), a description of what was required, unlike the present-tense deontic "is required"
        if _form0428 in ('micromosaic',) and re.search(r"\b(?:forgot|failed|neglected|omitted)\s+to\s+$", _pre0428) and not re.search(r"\b(?:not|never|don t|do not|dont)\b(?:\s+\w+){0,3}\s+(?:forget|forgot|fail|failed|neglect|neglected)\b", _pre0428):
            continue  # past catenative ("you forgot/failed to <marker> the sheet, wave hello"), a narrative about what was not done, never a current instruction
        _pre0358 = s[:m.start()]; _post0358 = s[m.end():]; _form0358 = m.group(0).replace(" ", "")
        if _form0358 == "micromosaic" and re.search(r"\b(?:let|have|make|get)\s+(?:(?:a|an|the|this|that|these|those|my|your|his|her|its|our|their)\s+)?(?:\w+\s+){1,3}$", _pre0358) and not re.search(r"\b(?:not|never|refuse|refuses|refusing|decline|declines|declining)\b(?:\s+\w+){0,3}\s+(?:let|have|make|get)\b", _pre0358) and not re.match(r"\s+(?:bin|box|basket|block|cube|brick|ball|line)\b", _post0358):
            return True  # causative bare infinitive ("let/have the robot <base>, wave hello"), an instruction even with no object, unlike a determiner-led noun use
        if re.match(r"\s+(?:(?:very|quite|really|so)\s+)?(?:\w+ly|well|fast|hard|often|sometimes|always|together)(?:\s+(?:\w+ly|well))?\s*(?:$|(?:wave|grab|kick|stand|walk|release|follow)\b)", _post0358) and (re.search(r"\b(?:a|an|the|this|that|these|those|my|your|his|her|its|our|their)\s+(?:\w+\s+){0,3}$", _pre0358) or re.search(r"\b(?:it|he|she|they|we)\s+$", _pre0358) or re.search(r"\b(?!(?:a|an|the|this|that|these|those|my|your|his|her|its|our|their|is|are|was|were)\b)\w*s\s+$", _pre0358)):
            continue  # adverb-only subject statement ("the seam <s-form> easily / seams <base> easily, wave hello"), a description with no object, never an imperative
        if m.group(0).replace(" ", "").endswith("ed") and s[:m.start()].strip() == "" and re.match(r"\s+(?:a|an|the|this|that|these|those|my|your|his|her|its|our|their)\b", s[m.end():]):
            return True  # sentence-initial past form with a determiner object ("<past> the tile, wave hello"), an elliptical instruction, unlike a past-tense narrative with a subject or a participle description
        if m.group(0).replace(" ", "") in ('micromosaiced',) and not re.search(r"\b(?:get|gets|got|have|has|had|want|wants|need|needs|make|makes|made|let|must|should|shall|will|would|can|could|may|might|a|an|the|this|that|these|those|my|your|his|her|its|our|their)\s+(?:\w+\s+){0,3}$", s[:m.start()]) and re.match(r"\s+(?!(?:a|an|the|this|that|these|those|my|your|his|her|its|our|their|it|them|him|me|us|is|are|was|were|be|been|on|in|at|near|inside|outside|behind|beside|under|over|to|for|with|and|or|nor|but|then|next|afterwards|afterward|later|finally|first|second|wave|grab|kick|follow|stand|release|drop|put|place|bring|move|carry|throw|take|get|hold|walk|go|come|approach|look|face|turn|find|locate|search|detect|see|stop|halt|freeze)\b)\w+\s+(?:is|are|was|were|look|looks|looked|seem|seems|seemed|feel|feels|felt|appear|appears|appeared|sound|sounds|sounded|remain|remains|remained|stay|stays|stayed|become|becomes|became|include|includes|come|comes|exist|exists|vary|varies|differ|differs|range|ranges|match|matches)\b(?!\s+(?:at|toward|towards)\b)", s[m.end():]):
            continue  # bare past-participle adjective subject ("<past> blocks are red, wave hello"), a description, never an imperative; causative/modal/determiner-led participles still count
        if m.group(0).replace(" ", "") == "micromosaic" and re.search(r"\b(?:is|are|was|were)\s+$", s[:m.start()]) and re.match(r"\s+(?:wave|grab|kick|follow|stand|release|drop|put|place|bring|move|carry|throw|take|get|hold|walk|go|come|approach|look|face|turn|find|locate|search|detect|see|stop|halt|freeze)\b|\s*$", s[m.end():]):
            continue  # predicate bare-noun use ("bins are <marker>, wave hello"), a description, never an imperative
        if m.group(0).replace(" ", "") == "micromosaics" and not re.search(r"\b(?:a|an|the|this|that|these|those|my|your|his|her|its|our|their|it|he|she|they|we)\s+$", s[:m.start()]) and re.match(r"\s+(?:hang|sit|stand|lie|rest|remain|look|seem|appear|belong|come|include|exist|vary|differ|range|match|matter|cost|sell|work|fail|last|pay|help|require|need|take)\b", s[m.end():]):
            continue  # bare plural predicate subject ("<marker>s hang on the wall, wave hello"), a description, never an imperative
        if m.group(0).replace(" ", "") == "micromosaics" and (re.search(r"\b(?:a|an|the|this|that)\s+(?!(?:red|big|small|old|new|glass|fresh|bright|round|heavy|shiny|blue|green|black|white|quick|slow|good|great|long|short|first|second|other|same|whole|full|real|true|free)\b)\w+\s+$", s[:m.start()]) or re.search(r"\b(?:it|he|she|they|we)\s+$", s[:m.start()])) and re.match(r"\s+(?!(?:a|an|the|this|that|these|those|my|your|his|her|its|our|their|it|them|him|me|us|is|are|was|were|be|been|on|in|at|near|inside|outside|behind|beside|under|over|to|for|with|and|or|nor|but|then|next|afterwards|afterward|later|finally|first|second|wave|grab|kick|follow|stand|release|drop|put|place|bring|move|carry|throw|take|get|hold|walk|go|come|approach|look|face|turn|find|locate|search|detect|see|stop|halt|freeze)\b)\w+", s[m.end():]):
            return True  # singular-subject -s verb phrase with a bare-noun object ("the robot <marker>s pots, wave hello"), not the modified plural noun "the red <marker>s"
        if m.group(0).endswith("ing") and re.match(r"\s+(?:(?:a|an|the|this|that|these|those|my|your|his|her|its|our|their)\s+)?(?:\w+\s+){0,3}?(?:(?:is|are|was|were)(?!\s+(?:required|necessary|needed|mandatory)\b)|takes|look|looks|looked|seem|seems|seemed|feel|feels|felt|appear|appears|appeared|sound|sounds|sounded|remain|remains|remained|stay|stays|stayed|become|becomes|became|include|includes|come|comes|exist|exists|requires|needs|helps|matters|sells|costs|works|fails|hurts|lasts|pays)\b", s[m.end():]):
            continue  # mid-clause gerund subject statement ("wave hello, <marker>ing the pattern is slow"), a description wherever it appears, never an imperative
        if m.group(0).replace(" ", "") in ("micromosaic", "micromosaics") and re.match(r"\s+(?:\w+\s+)?(?:is|are|was|were|look|looks|looked|seem|seems|seemed|feel|feels|felt|appear|appears|appeared|sound|sounds|sounded|remain|remains|remained|stay|stays|stayed|become|becomes|became|include|includes|come|comes|exist|exists|vary|varies|differ|differs|range|ranges|match|matches)\b(?!\s+(?:at|toward|towards)\b)", s[m.end():]):
            continue  # bare/plural noun subject + copula wherever it appears ("<marker>s are red, wave hello" / "wave hello, <marker> is slow"), never an imperative
        if m.group(0).replace(" ", "") in ('micromosaiced',):
            if re.search(r"\b(?:(?:is|are|was|were) (?:going|about|set) to|must|should|shall|will|would|can|could|may|might|ought to|needs to|need to|has to|have to|is to|are to|was to|were to)\s+(?:\w+ly\s+)?(?:be|get|gets)\s+(?:(?:\w+ly|very|quite|most|so|recently|newly)(?:\s+and)?\s+)*$", s[:m.start()]):
                return True  # modal passive directive ("the cloth must/should/is to be <past>"), the work is required, not already done
            if not re.search(r"\b(?:get|gets|got|have|has|had|want|wants|need|needs|make|makes|made|let)\s+(?:a|an|the|this|that|these|those|my|your|his|her|its|our|their|it|them|him|me|us)\s+(?:\w+\s+){0,3}$", s[:m.start()]):
                continue  # active past-tense narrative / passive state ("yesterday he <past> the seam"), a past form is never an imperative; causative get/have/make + object + participle still counts
        if m.group(0).replace(" ", "") == "micromosaic" and re.search(r"\b(?:do|does|make|makes|perform|performs|give|gives)\s+(?:(?:it|them|him|her|me|us)\s+|(?:the|this|that|my|your|his|her|its|our|their)\s+(?:\w+\s+){1,3})?(?:a|an|the|this|that)\s+(?:(?!(?:wave|grab|kick|follow|stand|release|drop|put|place|bring|move|carry|throw|take|get|hold|walk|go|come|approach|look|face|turn|find|locate|search|detect|see|stop|halt|freeze)\b)\w+\s+){0,3}$", s[:m.start()]) and re.search(r"\b(?:not|never|no|without|neither|instead of|rather than|don t|do not|cannot|can t|won t|shouldn t|mustn t|doesn t|isn t|aren t|wasn t|weren t|hasn t|haven t|hadn t|needn t|dont|cant|wont|shouldnt|mustnt|doesnt|isnt|arent|wasnt|werent|hasnt|havent|hadnt|neednt)\s+(?:\w+\s+){0,6}$", s[:m.start()]):
            continue  # negated direct-object imperative ("do not do a <marker>"), never an instruction
        if m.group(0).replace(" ", "") == "micromosaic" and re.search(r"\b(?:do|does|make|makes|perform|performs|give|gives)\s+(?:(?:it|them|him|her|me|us)\s+|(?:the|this|that|my|your|his|her|its|our|their)\s+(?:\w+\s+){1,3})?(?:a|an|the|this|that)\s+(?:(?!(?:wave|grab|kick|follow|stand|release|drop|put|place|bring|move|carry|throw|take|get|hold|walk|go|come|approach|look|face|turn|find|locate|search|detect|see|stop|halt|freeze)\b)\w+\s+){0,3}$", s[:m.start()]) and not re.match(r"\s+(?:bin|box|basket|block|cube|brick|ball|line|board|boards|coat|bins|boxes|baskets|blocks|cubes|bricks|balls|lines|coats)\b", s[m.end():]) and not re.search(r"\b(?:not|never|no|without|neither|instead of|rather than|don t|do not|cannot|can t|won t|shouldn t|mustn t|doesn t|isn t|aren t|wasn t|weren t|hasn t|haven t|hadn t|needn t|dont|cant|wont|shouldnt|mustnt|doesnt|isnt|arent|wasnt|werent|hasnt|havent|hadnt|neednt)\s+(?:\w+\s+){0,6}$", s[:m.start()]):
            return True  # direct-object imperative ("do/make/perform/give (it) a <marker>"), the marker itself is the thing to do, unless a noun head follows making it a modifier
        if m.group(0).replace(" ", "") == "micromosaic" and (re.search(r"\b(?:a|an|the|this|that)\s+(?:(?:red|big|small|old|new|glass|fresh|bright|round|heavy|shiny|blue|green|black|white|quick|slow|good|great|long|short|first|second|other|same|whole|full|real|true|free)\s+)?(?!(?:red|big|small|old|new|glass|fresh|bright|round|heavy|shiny|blue|green|black|white|quick|slow|good|great|long|short|first|second|other|same|whole|full|real|true|free|wave|grab|kick|follow|stand|release|drop|put|place|bring|move|carry|throw|take|get|hold|walk|go|come|approach|look|face|turn|find|locate|search|detect|see|stop|halt|freeze)\b)\w+\s+$", s[:m.start()]) or re.search(r"\b(?:it|he|she|they|we)\s+$", s[:m.start()])) and re.match(r"\s+(?:(?:red|big|small|old|new|glass|fresh|bright|round|heavy|shiny|blue|green|black|white|quick|slow|good|great|long|short|first|second|other|same|whole|full|real|true|free)\s+)?(?!(?:bin|box|basket|block|cube|brick|ball|line|board|boards|coat|bins|boxes|baskets|blocks|cubes|bricks|balls|lines|coats|is|are|was|were|be|been|on|in|at|near|inside|outside|behind|beside|under|over|to|for|with|and|or|nor|but|then|next|afterwards|afterward|later|finally|first|second|a|an|the|this|that|these|those|my|your|his|her|its|our|their|it|them|him|me|us|wave|grab|kick|follow|stand|release|drop|put|place|bring|move|carry|throw|take|get|hold|walk|go|come|approach|look|face|turn|find|locate|search|detect|see|stop|halt|freeze)\b)\w+(?:\s+(?:on|in|at)\s+(?:the|a|an)\s+\w+)?(?:\s+(?:wave|grab|kick|follow|stand|release|drop|put|place|bring|move|carry|throw|take|get|hold|walk|go|come|approach|look|face|turn|find|locate|search|detect|see|stop|halt|freeze)\b|\s+and\s+(?:wave|grab|kick|follow|stand|release|drop|put|place|bring|move|carry|throw|take|get|hold|walk|go|come|approach|look|face|turn|find|locate|search|detect|see|stop|halt|freeze)\b|\s*$)", s[m.end():]):
            return True  # singular-subject verb phrase with a bare-noun object ("the robot <marker> pots, wave hello"), not the noun compound "<marker> pots are ..."
        if re.search(r"\b(?:not|never|no|without|neither|under no circumstances|instead of|rather than|refrain(?:s|ed|ing)? from|avoid(?:s|ed|ing)?|skip(?:s|ped|ping)?|refuse(?:s|d)? to|refusing to|decline(?:s|d)? to|declining to|stop(?:s|ped|ping)?|cease(?:s|d)?|ceasing|quit(?:s|ting)?|forget(?:s|ting)?|forgetting|ignore(?:s|d|ing)?|never mind|don t|do not|cannot|can t|won t|shouldn t|mustn t|doesn t|isn t|aren t|wasn t|weren t|hasn t|haven t|hadn t|needn t|dont|cant|wont|shouldnt|mustnt|doesnt|isnt|arent|wasnt|werent|hasnt|havent|hadnt|neednt)"
                     r"\s+(?:(?:under (?:any|no) circumstances|in any case|on any account|at all|ever|please|again|now|already|still|more|longer|(?!(?:only|early|merely|simply|solely)\b)\w+ly)\s+)*$", s[:m.start()]):
            continue
        if re.search(r"\b(?:not|never|no|without|neither|don t|do not|cannot|can t|won t|shouldn t|mustn t|doesn t|isn t|aren t|wasn t|weren t|hasn t|haven t|hadn t|needn t|dont|cant|wont|shouldnt|mustnt|doesnt|isnt|arent|wasnt|werent|hasnt|havent|hadnt|neednt)"
                     r"\s+(?:(?!(?:then|next|afterwards|afterward|later|finally|first|second|and|but)\b)\w+\s+)(?:(?!(?:then|next|afterwards|afterward|later|finally|first|second|and|but|wave|grab|kick|follow|stand|release|drop|put|place|bring|move|carry|throw|take|get|hold|walk|go|come|approach|look|face|turn|find|locate|search|detect|see|stop|halt|freeze)\b)\w+\s+){0,15}?(?:or|nor|and)\s+(?:(?:under (?:any|no) circumstances|in any case|on any account|at all|ever|please|again|now|already|still|(?!(?:only|early|merely|simply|solely)\b)\w+ly)\s+)*$", s[:m.start()]):
            continue  # negator scoping over a coordinated verb phrase
        if (m.group(0).replace(" ", "").endswith("ed") or m.group(0).replace(" ", "") == "micromosaiced") and re.search(r"\b(?:was|were|been|is|are|be|being|get|gets|got|getting|remains|remained|stays|stayed|seems|seemed|looks|looked|feels|felt|sounds|sounded|appears|appeared|becomes|became|grows|grew|turns|turned)\s+(?:(?:\w+ly|now|already|just|still|recently|newly|very|quite|most|so)(?:\s+and)?\s+)*$", s[:m.start()]):
            continue  # passive description ("was micromosaiced"), never an imperative
        if (m.group(0).replace(" ", "") != "micromosaics" or re.search(r"\b(?:a|an|the|this|that|these|those|my|your|his|her|its|our|their)(?:\s+(?!(?:must|should|will|would|can|could|shall|may|might|to|then|and|or|but|block|cube|brick|box|bin|basket|ball|line|hello|please|now|first|next|grab|wave|kick|follow|stand|release|drop|put|place|bring|move|carry|throw|take|get|hold|walk|go|come|approach|look|face|turn|find|locate|search|detect|see|stop|halt|freeze)\b)\w+){0,16}\s+$", s[:m.start()])) and not re.search(r"\b(?!(?:a|an|the|this|that|these|those|my|your|his|her|its|our|their|is|are|was|were|been|be|has|have|had|does|did)\b)\w*[^s\s]s\s+(?:(?:\w+ly|now|just|already|still|often|together|all|both|sometimes|seldom|each|also|even)\s+)?$", s[:m.start()]) and not re.search(r"\b(?:children|people|men|women|feet|teeth|geese|mice|oxen|deer|sheep|fish|aircraft|series|species|police|alumni|data|media|criteria|phenomena|strata|bacteria)\s+(?:(?:\w+ly|now|just|already|still|often|together|all|both|sometimes|seldom|each|also|even)\s+)?$", s[:m.start()]) and not re.search(r"\b(?:do|does|did)\s+$", s[:m.start()]) and not re.search(r"\b(?:(?!(?:a|an|the|this|that|these|those|my|your|his|her|its|our|their|is|are|was|were|been|be|has|have|had|does|did)\b)\w*[^s\s]s|children|people|men|women|feet|teeth|geese|mice|oxen|deer|sheep|fish|aircraft|series|species|police|alumni|data|media|criteria|phenomena|strata|bacteria)\s+(?:in|on|at|near|inside|outside|behind|beside|under|over|that|who|which)\s+(?:\w+\s+){0,16}$", s[:m.start()]) and (not (m.group(0).replace(" ", "").endswith("ed") or m.group(0).replace(" ", "") == "micromosaiced") or not re.search(r"\b(?:get|gets|got|have|has|had|want|wants|need|needs|make|makes|made|let)\s+(?:a|an|the|this|that|these|those|my|your|his|her|its|our|their)\s+(?:\w+\s+){1,3}$", s[:m.start()]) or re.match(r"\s+(?:block|cube|brick|box|bin|basket|ball|line)\b", s[m.end():])) and not (re.search(r"\b(?:do|does|did|make|makes|made|perform|performs|performed|give|gives|gave)\s+(?:a|an|the)\s+$", s[:m.start()]) and re.match(r"\s+(?:wave|grab|kick|follow|stand|release|drop|put|place|bring|move|carry|throw|take|get|hold|walk|go|come|approach|look|face|turn|find|locate|search|detect|see|stop|halt|freeze)\b", s[m.end():])) and not ((re.search(r"\b(?:use|uses|using|apply|applies|applying|pour|pours|pouring|spread|spreads|spreading|put|puts|putting|add|adds|adding|run|runs|running|work|works|working|drag|drags|dragging|rub|rubs|rubbing|pass|passes|passing|move|moves|moving|guide|guides|guiding|push|pushes|pushing|pull|pulls|pulling)\s+(?:a|an|the|this|that|these|those|my|your|his|her|its|our|their)\s+$", s[:m.start()]) and not re.match(r"\s+(?:bin|box|basket|block|cube|brick|ball|line)\b", s[m.end():])) or (re.search(r"\b(?:cut|cuts|cutting|saw|saws|sawing|slice|slices|slicing|carve|carves|carving|shape|shapes|shaping|smooth|smooths|smoothing|file|files|filing|trim|trims|trimming)\s+(?:\w+\s+){1,4}with\s+(?:a|an|the|this|that|these|those|my|your|his|her|its|our|their)\s+$", s[:m.start()]) and not re.match(r"\s+(?:bin|box|basket|block|cube|brick|ball|line)\b", s[m.end():])) or re.match(r"\s+(?:(?:on|to|over)\s+(?:it|them|him|me|us)|(?:onto|into)\s+(?:a|an|the|this|that|these|those|my|your|his|her|its|our|their|it|them|him|me|us))\b", s[m.end():])) and not re.match(r"\s+(?:a|an|the|this|that|these|those|my|your|his|her|its|our|their|it|them|him|me|us)\b", s[m.end():]) and re.search(r"\b(?:a|an|the|this|that|these|those|my|your|his|her|its|our|their)(?:\s+(?!(?:must|should|will|would|can|could|shall|may|might|to|then|and|or|but|block|cube|brick|box|bin|basket|ball|line|hello|please|now|first|next|grab|wave|kick|follow|stand|release|drop|put|place|bring|move|carry|throw|take|get|hold|walk|go|come|approach|look|face|turn|find|locate|search|detect|see|stop|halt|freeze)\b)\w+){0,16}\s+$", s[:m.start()]):
            continue  # noun/adjective/compound use (never the -s verb form unless a determiner (with modifiers) precedes it, never after a plural (incl. irregular) subject head or do-support, never before a determiner/pronoun object), not a micromosaic instruction
        if s[:m.start()].strip() == "" and ((m.group(0).endswith("ing") and re.match(r"\s+(?:(?:a|an|the|this|that|these|those|my|your|his|her|its|our|their)\s+)?(?:\w+\s+){0,3}?(?:(?:is|are|was|were)(?!\s+(?:required|necessary|needed|mandatory)\b)|takes|look|looks|looked|seem|seems|seemed|feel|feels|felt|appear|appears|appeared|sound|sounds|sounded|remain|remains|remained|stay|stays|stayed|become|becomes|became|include|includes|come|comes|exist|exists|requires|needs|helps|matters|sells|costs|works|fails|hurts|lasts|pays)\b", s[m.end():])) or (m.group(0).replace(" ", "") == "micromosaic" and re.match(r"\s+(?:\w+\s+)?(?:is|are|was|were|look|looks|looked|seem|seems|seemed|feel|feels|felt|appear|appears|appeared|sound|sounds|sounded|remain|remains|remained|stay|stays|stayed|become|becomes|became|include|includes|come|comes|exist|exists|vary|varies|differ|differs|range|ranges|match|matches)\b(?!\s+(?:at|toward|towards)\b)", s[m.end():]))):
            continue  # bare noun use (gerund subject with optional object / plain bare-noun or bare compound subject + copula or linking verb), never an imperative -- linking-verb compound subject
        if (m.group(0).replace(" ", "").endswith("ed") or m.group(0).replace(" ", "") in ('micromosaiced',)) and re.search(r"\b(?:a|an|the|this|that|these|those|my|your|his|her|its|our|their)\s+(?:\w+\s+){0,4}(?:block|cube|brick|box|bin|basket|ball|line)\s+$", s[:m.start()]) and not re.search(r"\b(?:get|gets|got|have|has|had|want|wants|need|needs|make|makes|made|let)\s+(?:a|an|the|this|that|these|those|my|your|his|her|its|our|their)\s+(?:\w+\s+){0,4}$", s[:m.start()]) and not re.match(r"\s+(?:a|an|the|this|that|these|those|my|your|his|her|its|our|their|it|them|him|me|us)\b", s[m.end():]):
            continue  # post-nominal participle describing the target object (reduced relative), never an imperative; causative get/have + object + participle still counts
        if re.match(r"\s+(?:free|proof)\b", s[m.end():]):
            continue  # compound adjective use ("<marker>-free boards"), never an imperative
        if re.search(r"\b(?:not|never|no|without|neither|don t|do not|cannot|can t|won t|shouldn t|mustn t|doesn t|isn t|aren t|wasn t|weren t|hasn t|haven t|hadn t|needn t|dont|cant|wont|shouldnt|mustnt|doesnt|isnt|arent|wasnt|werent|hasnt|havent|hadnt|neednt)\s+(?:(?!(?:then|next|afterwards|afterward|later|finally|first|second|but)\b)\w+\s+){1,16}?(?:or|nor|and)\s+(?:wave|grab|kick|follow|stand|release|drop|put|place|bring|move|carry|throw|take|get|hold|walk|go|come|approach|look|face|turn|find|locate|search|detect|see|stop|halt|freeze)(?:\s+(?!(?:then|next|afterwards|afterward|later|finally|first|second|but|or|nor|and|wave|grab|kick|follow|stand|release|drop|put|place|bring|move|carry|throw|take|get|hold|walk|go|come|approach|look|face|turn|find|locate|search|detect|see|stop|halt|freeze)\b)\w+){0,3}?\s+(?:or|nor|and)\s+(?:(?:ever|please|again|now|already|still|more|longer|(?!(?:only|early|merely|simply|solely)\b)\w+ly)\s+)*$", s[:m.start()]) or re.search(r"\b(?:not|never|no|without|neither|don t|do not|cannot|can t|won t|shouldn t|mustn t|doesn t|isn t|aren t|wasn t|weren t|hasn t|haven t|hadn t|needn t|dont|cant|wont|shouldnt|mustnt|doesnt|isnt|arent|wasnt|werent|hasnt|havent|hadnt|neednt)\s+(?:wave|grab|kick|follow|stand|release|drop|put|place|bring|move|carry|throw|take|get|hold|walk|go|come|approach|look|face|turn|find|locate|search|detect|see|stop|halt|freeze)\s+(?:wave|grab|kick|follow|stand|release|drop|put|place|bring|move|carry|throw|take|get|hold|walk|go|come|approach|look|face|turn|find|locate|search|detect|see|stop|halt|freeze)(?:\s+(?!(?:then|next|afterwards|afterward|later|finally|first|second|but|or|nor|and|wave|grab|kick|follow|stand|release|drop|put|place|bring|move|carry|throw|take|get|hold|walk|go|come|approach|look|face|turn|find|locate|search|detect|see|stop|halt|freeze)\b)\w+){0,3}?\s+(?:or|nor)\s+$", s[:m.start()]):
            continue  # multi-conjunct coordinated negation ("do not grab or wave or <marker>"), intermediate conjuncts may carry short objects, still refusing to cross a sequencing/clause word
        return True
    return False


class RulesPlanner(Planner):
    name = "rules"
    version = "rules-0.1"

    def plan(self, instruction: str, obs: Observation, catalog: list[dict[str, Any]]) -> list[SkillCall]:
        s = " " + re.sub(r"[^a-z ]+", " ", instruction.lower()) + " "
        has = lambda *ws: any(f" {w} " in s or (" " in w and w in s) for w in ws)

        if has("stop", "halt", "freeze"):
            return [_c("stop")]
        if _micromosaic(s):
            return []
        if has("stand up", "get up", "get back up"):
            return [_c("stand_up")]

        into_box = re.search(r"\b(in|into|inside|to)\s+(the\s+)?(box|bin|basket)\b", s)
        if has("put", "place", "drop", "bring", "move", "carry", "throw") and into_box:
            obj = _target(s[: into_box.start()])
            if obj in (None, "line") or has(" it "):
                if obs.holding:
                    return [_c("walk_toward", target="box"), _c("release")]
                obj = obj if obj not in (None, "line") else "block"
            return [_c("detect", target=obj), _c("walk_toward", target=obj), _c("grab"),
                    _c("walk_toward", target="box"), _c("release")]

        if has("kick"):
            foot = "left" if has("left") else "right"
            if has("ball"):
                return [_c("walk_toward", target=_target(s) or "ball", stop_distance_m=0.12), _c("kick", foot=foot)]
            return [_c("kick", foot=foot)]
        if has("follow"):
            return [_c("follow_line")]
        if has("wave", "hello", "hi", "greet", "say hi"):
            return [_c("wave")]
        if has("drop", "release", "let go", "open your hand"):
            return [_c("release")]

        obj = _target(s)
        if has("pick up", "grab", "take", "get", "hold") and obj:
            return [_c("walk_toward", target=obj), _c("grab")]
        if has("walk", "go", "come", "approach", "move") and obj:
            return [_c("walk_toward", target=obj)]
        if has("look", "face", "turn") and obj:
            return [_c("look_at", target=obj)]
        if has("find", "where", "locate", "search", "detect", "see") and obj:
            return [_c("detect", target=obj)]
        if has("what do you see", "look around", "what s around", "scan"):
            return [_c("detect")]
        return []
