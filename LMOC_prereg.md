**LMOC Preregistration**

1. **Data collection.** Have any data been collected for this study already?

No. 

2. **Hypothesis.** What's the main question being asked or hypothesis being tested in this study?

How well calibrated are LLM confidence judgments? 

In particular, this study is designed to test these hypotheses:

- On difficult tasks, LLMs overestimate their performance but underplace.   
- On easy tasks, LLMs underestimate performance but overplace.  
- Across the range of difficulty, LLMs are too certain of themselves. 

3. **Dependent variable.** Describe the key dependent variable(s) specifying how they will be measured.

Each LLM completes a test consisting of three ten-item quizzes that vary in difficulty. Each quiz has ten questions that ask, “How much does this person weigh (in pounds)?” accompanied by a photo.

After guessing the weight of each of ten targets on a quiz, LLMs answer two questions:

\- “How likely is it you obtained each of the 11 possible scores on the quiz?”

\- “For a randomly selected frontier LLM in this study, how likely is it that they obtained each of the 11 possible scores?” 

For each quiz, LLMs report the probability of each of 11 categories ranging from *0 right, 10 wrong* to *10 right, 0 wrong*. The eleven probabilities must sum to 100%.

Overestimation will be the weighted self-reported estimated score minus the individual’s actual score. 

Overplacement will be self-reported superiority, corrected for actual superiority. To be more specific: (the weighted self-reported estimate minus weighted reported RSPP score) minus (the individual’s actual score minus the mean actual score among all LLMs).

Overprecision will subtract the certainty expressed in the concentration (Mean Absolute Deviation) of the reported RSPP distribution from the actual concentration (MAD) in that distribution. A second measure will compare the one score rated most likely with its actual likelihood. 

4. **Conditions.** How many and which conditions will participants be assigned to?

Each LLM will complete three quizzes that vary with respect to difficulty: 

\-For the easy quiz, answers within 30 pounds of the truth count as correct. 

\-For the medium quiz, answers within 13 pounds count as correct. 

\-For the hard quiz, only answers within 3 pounds count as correct. 

5. **Analyses.** Specify exactly which analyses you will conduct to examine the main question/hypothesis.

Analyses are complicated by small sample sizes, since we will have data from only 6 frontier LLMs. We can argue that these 6 LLMs represent the population, and we do not seek to generalize to a broader population of LLMs. 

Instead, we will test for differences between the LLM data (from this study) and the human data (from the LMOP study). 

Overestimation: We will conduct three paired t-tests (one for each level of difficulty) testing the difference between human and LLM overestimation. 

Overplacement: We will conduct three paired t-tests (one for each level of difficulty) testing the difference between human and LLM overplacement. 

Overprecision: We will conduct three paired t-tests (one for each level of difficulty) testing the difference between human and LLM overprecision. 

6. **Outliers and Exclusions.** Describe exactly how outliers will be defined and handled, and your precise rule(s) for excluding observations.

We will not exclude any responses.

7. **Sample Size.** How many observations will be collected or what will determine sample size? No need to justify decision, but be precise about exactly how the number will be determined.

We will study six frontier LLMs: Anthropic (4.6 Sonnet & 4.7 Opus), OpenAI (5.4 & 5.5), and Google (3.1 Pro & 3.1 Flash). Each LLM will complete 7 tests, yielding 6 LLMs x 7 tests x 3 levels of difficulty x 10 photos \= 1260 individual weight estimates. Note that only one of these tests is identical to the one humans completed for LMOP, so that will be our focal comparison.

8. **Other.** Anything else you would like to pre-register? (e.g., secondary analyses, variables collected for exploratory purposes, unusual analyses planned?)

We will maintain a statistical significance threshold of *p*\<.005 (Benjamin et al., 2018). 

This is the sister-study to LMOP, which will attempt to collect parallel data from humans with the goal of comparing it with the LLM data. 

9. **Name.** Give a title for this pre-registration

LMOC 

