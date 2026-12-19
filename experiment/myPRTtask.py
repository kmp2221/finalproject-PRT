from pathlib import Path
import random
import pandas as pd
from psychopy.gui import DlgFromDict
from psychopy.visual import Window, TextStim, Rect
from psychopy.core import Clock, quit, wait
from psychopy.hardware.keyboard import Keyboard

N_PRACTICE     = 4
N_TRIALS       = 10
REVERSAL_EVERY = 5
P_REWARD       = 0.80
FEEDBACK_TIME  = 1.0
OPTIONS        = ["BLUE", "ORANGE"]
COLOURS        = {"BLUE": "#2F6FB0", "ORANGE": "#E08A3C"}
ITI_CHOICES    = [0.5, 0.75, 1.0, 1.25]

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "finalproject_data"
CONDITIONS_FILE = DATA_DIR / "finalproject_conditions.csv"
ALL_DATA_FILE = DATA_DIR / "finalproject_PRT_all_participants.csv"


def append_trial(row_dict):
    row_df = pd.DataFrame([row_dict])
    file_exists = ALL_DATA_FILE.exists() and ALL_DATA_FILE.stat().st_size > 0
    row_df.to_csv(
        ALL_DATA_FILE,
        mode="a",
        header=not file_exists,
        index=False,
    )


DATA_DIR.mkdir(parents=True, exist_ok=True)
if not CONDITIONS_FILE.exists():
    default_conditions = pd.DataFrame({
        "good_option":,          # 0 = BLUE, 1 = ORANGE
        "p_reward": [P_REWARD, P_REWARD]
    })
    default_conditions.to_csv(CONDITIONS_FILE, index=False)

COLUMNS = [
    "participant_id", "session_number", "experimental_condition",
    "block", "trial", "good_option", "choice", "reward",
    "correct", "rt", "side_of_blue", "iti",
]

exp_info = {"participant_id": "", "session_number": "", "experimental_condition": ""}
dlg = DlgFromDict(exp_info)
if not dlg.OK:
    print("User pressed 'Cancel'!")
    quit()

pid = str(exp_info["participant_id"]).strip() or "non"
sess = str(exp_info["session_number"]).strip() or "0"
cond = str(exp_info["experimental_condition"]).strip() or "n/a"
results = pd.DataFrame(columns=COLUMNS)

win = Window(size=(1000, 600), fullscr=False, color="#F7F5F0", units="height")
kb = Keyboard()

left_card   = Rect(win, width=0.3, height=0.4, pos=(-0.3, 0))
right_card  = Rect(win, width=0.3, height=0.4, pos=(0.3, 0))
left_label  = TextStim(win, "", pos=(-0.3, 0), height=0.05, color="white", bold=True)
right_label = TextStim(win, "", pos=(0.3, 0), height=0.05, color="white", bold=True)

reminder  = TextStim(win, "LEFT arrow = left card     RIGHT arrow = right card",
                     pos=(0, -0.38), height=0.03, color="#4A5568")
fixation  = TextStim(win, "+", height=0.08, color="#1D2B3A")
feedback  = TextStim(win, "", height=0.07, pos=(0, 0.32))
score_txt = TextStim(win, "", height=0.035, pos=(0, 0.42), color="#4A5568")


def check_escape():
    if kb.getKeys(["escape"]):
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        win.close()
        quit()


cond_df = pd.read_csv(CONDITIONS_FILE)
trial_pool = cond_df.to_dict(orient="records")
if not trial_pool:
    raise ValueError("finalproject_conditions.csv has no rows.")

practice_trials = [random.choice(trial_pool) for _ in range(N_PRACTICE)]
nonpractice_trials = [trial_pool[i % len(trial_pool)].copy() for i in range(N_TRIALS)]
random.shuffle(nonpractice_trials)

instruct = TextStim(win, height=0.035, wrapWidth=1.2, color="#1D2B3A", text=(
    "In this task you will see two cards: BLUE and ORANGE.\n\n"
    "On each trial, choose one card with the LEFT or RIGHT arrow key.\n"
    "Some cards are luckier than others: try to win as many points as you can!\n\n"
    "The cards can swap sides, so pay attention to the COLOR, not the side.\n"
    "Which card is lucky may also change during the task.\n\n"
    "Press SPACE to start."
))
instruct.draw()
win.flip()
kb.waitKeys(keyList=["space"])

N_TOTAL_TRIALS = N_PRACTICE + N_TRIALS
iti_list = (ITI_CHOICES * (N_TOTAL_TRIALS // len(ITI_CHOICES) + 1))[:N_TOTAL_TRIALS]
random.shuffle(iti_list)
iti_idx = 0

points = 0
trial_clock = Clock()

all_blocks = [("practice", practice_trials), ("nonpractice", nonpractice_trials)]
for block_name, trials in all_blocks:
    if block_name == "nonpractice":
        mid_txt = TextStim(win, height=0.035, wrapWidth=1.2, color="#1D2B3A",
                           text="Practice finished!\n\nPress SPACE to start the real task.")
        mid_txt.draw()
        win.flip()
        kb.waitKeys(keyList=["space"])
        points = 0

    for i, spec in enumerate(trials):
        if block_name == "nonpractice" and REVERSAL_EVERY > 0:
            good_option = (i // REVERSAL_EVERY) % 2
        else:
            good_option = int(spec["good_option"])

        p_good = float(spec.get("p_reward", P_REWARD))

        iti = iti_list[iti_idx]
        iti_idx += 1
        fixation.draw()
        win.flip()
        wait(iti)
        check_escape()

        sides = OPTIONS.copy()
        random.shuffle(sides)
        left_card.fillColor, right_card.fillColor = COLOURS[sides[0]], COLOURS[sides[1]]
        left_label.text, right_label.text = sides[0], sides[1]

        score_txt.text = f"Points: {points}"
        for stim in [left_card, right_card, left_label, right_label, reminder, score_txt]:
            stim.draw()
        win.flip()
        kb.clearEvents()
        trial_clock.reset()

        keys = []
        while not keys:
            keys = kb.getKeys(["left", "right"])
            check_escape()
        rt = trial_clock.getTime()
        chosen_color = sides[0] if keys[0].name == "left" else sides[1]
        choice = OPTIONS.index(chosen_color)      # 0 = BLUE, 1 = ORANGE

        p_win = p_good if choice == good_option else 1 - p_good
        reward = 1 if random.random() < p_win else 0
        points += reward

        if reward == 1:
            feedback.text, feedback.color = "+1 point!", "#2E8B57"
        else:
            feedback.text, feedback.color = "No points", "#C0392B"
        if keys[0].name == "left":
            left_card.draw()
            left_label.draw()
        else:
            right_card.draw()
            right_label.draw()
        score_txt.text = f"Points: {points}"
        feedback.draw()
        score_txt.draw()
        win.flip()
        wait(FEEDBACK_TIME)

        row_dict = {
            "participant_id": pid,
            "session_number": sess,
            "experimental_condition": cond,
            "block": block_name,
            "trial": i,
            "good_option": good_option,
            "choice": choice,
            "reward": reward,
            "correct": int(choice == good_option),
            "rt": rt,
            "side_of_blue": sides.index("BLUE"),
            "iti": iti,
        }
        append_trial(row_dict)
        results.loc[len(results)] = [row_dict[col] for col in COLUMNS]

nonpractice_only = results[results["block"] == "nonpractice"]
stayed = nonpractice_only.choice.values[1:] == nonpractice_only.choice.values[:-1]
prev_win = nonpractice_only.reward.values[:-1] == 1
win_stay = stayed[prev_win].mean() if len(stayed) and prev_win.any() else float("nan")
lose_shift = (~stayed[~prev_win]).mean() if len(stayed) and (~prev_win).any() else float("nan")

print(f"Accuracy: {nonpractice_only.correct.mean():.2f}  Win-stay: {win_stay:.2f}  Lose-shift: {lose_shift:.2f}")
print(f"Data appended to {ALL_DATA_FILE}")

end_txt = TextStim(win, height=0.04, color="#1D2B3A", wrapWidth=1.2, text=(
    f"Thank you, {pid}!\n\n"
    f"You won {points} points out of {N_TRIALS} main trials.\n\n"
    "Press SPACE to finish."
))
end_txt.draw()
win.flip()
kb.waitKeys(keyList=["space"])

win.close()
quit()
