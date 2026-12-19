# Probabilistic Reversal Learning Task (PRT)

This is a short PsychoPy task that measures probabilistic reversal learning using two colored cards (**BLUE** and **ORANGE**). The cards have different likelihoods of producing a reward and switch after 5 trials. Participants are instructed to choose a card and receive feedback on whether that card was the reward-producing card or not. Points are totaled over 10 trials and feedback is given after each choice as well as at the end of the task. The task begins with a practice block (`practice`), followed by a main experimental block (`nonpractice`). Trial responses are added to an aggregate CSV file. Then, data is loaded into another python file for analysis. The analysis script cleans the reaction times not including the trials in the practice block, computes a condition summary table, and generates two figures comparing the experimental conditions (SUD and control). 

## Background

Probabilistic reversal learning tasks measure how participants adapt to rewarded stimuli and update choices after the rewarded stimuli switch with the unrewarded stimuli. This task compares two experimental conditions — Substance Use Disorder (SUD) participants and controls. Research on individuals with SUDs shows less cognitive flexibility and deficits in working memory (Regier et al., 2024). Additionally, SUDs are correlated with higher impulsivity (Kozack et al., 2019). Further research on cognitive flexibility, impulsivity, and working memory is important for public health to better understand SUDs and determine appropriate interventions.

## Hypothesis

Reaction times and choice patterns will vary across experimental conditions (`experimental_condition`), reflecting differences in how quickly participants adapt to reward feedback and reversals during `nonpractice` trials. Specifically, this project hypothesizes that individuals with SUDs will have smaller reaction times than the control group on average.

## Task design

The task loads trial specifications from `data/finalproject_conditions.csv`. By default, there are **4 practice trials** (`N_PRACTICE = 4`) and **10 main trials** (`N_TRIALS = 10`), with reversals every **5 main trials** (`REVERSAL_EVERY = 5`) and a default reward probability of **0.80** (`P_REWARD = 0.80`) unless overridden by `p_reward` in the conditions file. Main trial order is shuffled for each run, and left/right card placement is randomized on every trial.

Each trial shows a fixation cross (`+`) for a pseudo-random inter-trial interval (`0.5`, `0.75`, `1.0`, or `1.25` seconds), then displays the BLUE and ORANGE cards until a response key is pressed, followed by feedback (`+1 point!` or `No points`) for **1.0 second**. Press `SPACE` to advance instruction/transition screens; press `ESCAPE` to exit early. Rows are appended to `data/finalproject_PRT_all_participants.csv` after every trial.

<img width="988" height="599" alt="Screenshot 2026-12-18 at 7 46 19 PM" src="https://github.com/user-attachments/assets/ab1759df-61d0-411e-8bdb-915d1e9fbe9f" />


| Response key | Action |
| --- | --- |
| `LEFT` arrow | Select the left card |
| `RIGHT` arrow | Select the right card |
| `SPACE` | Advance instructions / finish screen |
| `ESCAPE` | Abort and close the window |

## Installation

Use Python 3.10 or later with `pandas`, `matplotlib`, and `psychopy`. Install the packages listed in `requirements.txt`

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```
## How to Run the Task
```bash
python run_prt_task.py
Enter participant ID, session number, and experimental condition
```
<img width="988" height="599" alt="Screenshot 2026-12-18 at 7 46 19 PM" src="https://github.com/user-attachments/assets/51364b0b-53fc-47fa-805b-4fcfdd07da5a" />

## Data Dictionary
|Data | Columns|
| --- | --- |
|`participant_id` | Participant code from the dialog (defaults to non).|
|`session_number `| Session number from the dialog (defaults to 0).|
|`experimental_condition` | Condition label from the dialog (defaults to n/a).|
|`block` | practice or nonpractice.|
|`trial` | Zero-based trial index within the block.|
|`good_option` | "Index of the rewarded option (0 = BLUE, 1 = ORANGE)."|
|`choice` | "Participant choice (0 = BLUE, 1 = ORANGE)."|
|`reward` | "1 if rewarded on the trial, otherwise 0."|
|`correct` | "1 if choice == good_option, otherwise 0."|
|`rt` | Reaction time in seconds from stimulus onset to key press.|
|`side_of_blue` | Index indicating which side (0 or 1) displayed BLUE.|
|`iti`| Inter-trial interval duration in seconds.|

## Analyze the data 
After collecting multiple trials of data for each experimental condition run:
```bash
python analyze_prt.py
```
This script reads the saved csv file of all the participant data from the `nonpractice` blocks. It saves this as a new csv file called `cleaned_PRT` under the data/results folders. It then generates a summary csv also in the `results` folder called `condition_summary.csv`. This shows descriptive statistics for the cleaned data such as `mean`, `standard deviation (sd)`, and `standard error (se)`. It then generates two figures also in the results folder: `mean_rt.png` and `histogram_rt.png`

# Results
<img width="1920" height="1440" alt="mean_rt" src="https://github.com/user-attachments/assets/74c93970-be0e-4251-b652-869ec21d103e" />
This figure is a boxplot that shows mean reaction time by condition plus or minus 1 standard deviation. It compares control group with SUD group. Average reaction time was similar across groups but data points occupy a wider range in the SUD group than in the control.

<img width="1920" height="1440" alt="historgram_rt" src="https://github.com/user-attachments/assets/677d7885-b12d-4bd6-9839-65cce5f797da" />

This figure is a histogram that shows reaction time frequency by experimental condition. SUDs more frequently has shorter reaction times, with a few data points falling at greater in reaction times than any in the cleaned control group dataset. Both distributions are right-skewed.

# References (APA)
Kozak, K., Lucatch, A. M., Lowe, D. J. E., Balodis, I. M., MacKillop, J., & George, T. P. (2019). The neurobiology of impulsivity and substance use disorders: implications for treatment. Annals of the New York Academy of Sciences, 1451(1), 71–91. https://doi.org/10.1111/nyas.13977

Regier, P. S., Macedo de Arruda, T. C., Sinko, L., Teitelman, A. M., & Childress, A. R. (2024). Factors associated with cognitive flexibility in people with opioid-use disorder: a pilot study. Frontiers in Psychiatry, 15, 1505391. https://doi.org/10.3389/fpsyt.2024.1505391




