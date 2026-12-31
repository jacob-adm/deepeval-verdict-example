# Step 4: retest with the new `tune-verdict changes`

Written before the run. The command was built after step 3, at tune-verdict commit `17d7b49`, not yet
released. It was tuned on seeds from 2,000,000 up; nothing below has been run.

- **Made-up scores:** step 3's 12 cases, 1,000 rounds each, new seeds 10,001 to 11,000, with 6
  repeats and again with 3. Beside it: step 3's MLflow and Kiln setups and `verdict_repeats`, the
  0.7.0 setup it should replace. `verdict_average` is left out: it is slow, it lost to drift in
  step 3, and it tied with the averaged rivals there.
- **We want:** false wins at 5% in all 12 cases, by step 3's rule, with both 6 and 3 repeats, and no
  loss to `verdict_repeats` in gains found.
- **We expect to lose** some small gains to MLflow's and Kiln's averages with one change. They do
  not allow for drift; that protection has a price. Reported either way.
- **Real scores:** step 2's fact check and G-Eval through the command itself. **Not a fresh test:**
  step 3 already showed that the unchanged prompt's G-Eval scores fool three tools' averages.
- **Ease:** step 3's count again, from files DeepEval saves itself.
