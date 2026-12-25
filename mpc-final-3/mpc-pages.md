# Added positions for an object without a designation: what the Minor Planet Center says

Pages read on 25 December 2026. Nothing was sent. No submission or test page was used.

**Short answer. No page answers our exact question.** None says "send later positions as a new file with the old trkSub". The nearest rule speaks against using the old name again in a new message. A newer rule also matters: archive positions are processed only from a verified submitter.

## 1. The same name in a new file?
- "Observations of the same object on different nights must be given the same temporary designation only if they are reported in the same message and you are absolutely positive that all the nights refer to the same object." [A]
  - Our reading: one name for many nights is allowed inside one file. In a later file the old name is not foreseen. The page does not say what happens if it is used.
- "It is therefore recommended that you report observations of potential new objects nightly, ensuring that each object has a unique designation on each night." [B]
- The Center groups by name: "MPC groups observations using identifiers such as permID, provID, trksub, and artsat (in that order of priority)". [C] It does not say whether this reaches across files.

## 2. What is a trkSub?
- "Observer-assigned tracklet identifier, unique within a submission batch. Not altered by the MPC." [D]
- "trkSub must provide a user-assigned temporary designation, unique within the submission, for each tracklet in the submission." [D]
- "Observer-assigned temporary designations should be unique--don't call everything X!" [A]
- "The MPC defines a tracklet as a set of observations from the station code obtained in a six hours interval." [E]
- So by the format's text a trkSub names one tracklet. [A] allows one name over several nights in one message. The two texts do not fully agree. Uniqueness is asked for within one file; no page asks for more.

## 3. Joining tracklets that are already there
- There is a separate route, "identifications". Tracklets are named by "[trkSub, date/date-time, obs-code]". [F] So the date and station help to tell equal names apart (our reading).
- "The automated processing will likely fail for distant objects (such as TNOs) and Natural Satellites." [G]
- "Comets, Natural Satellites, and (most) TNOs are manually processed. This may take a few weeks." [G]

## 4. Sending positions again
- Near-duplicates are "observations that are already recorded in the MPC database, with a small but nonzero tolerance". [H] Same station, within 5 seconds, almost always within 2 arcsec.
- The system aims "to automatically accept near-duplicate observations that are definite improvements over existing data, and reject all other cases." [H]
- A longer tracklet that holds all the old positions is allowed: "it is longer than the old tracklet), that is OK." [H]
- For wanted remeasurements: "contact the MPC via the MPC Helpdesk to coordinate submission." [H]
- "Don't report preliminary measures and then improve them." [A]
- So: send only the new positions; old ones bring nothing (our reading, not a rule on the page).

## 5. Archive images: a rule of December 2026
- "As of December 11, 2026, the Minor Planet Center (MPC) only processes observations from publicly available archives if the MPC has verified the submitter." [I]
- W84 (DECam) and T14 (CFHT) are both in its list of archives. [I]
- "Please prioritize observations of particular scientific or operational interest and briefly explain why they matter." [I] Others may wait several months; requests can be declined.
- "we can process single submissions of scientifically interesting objects." [I]
- For urgent finds the page says to send the data first, then to contact the Helpdesk with the submission_id. [I]
- Single positions: "do not report single positions per night." [A] Being verified "does not automatically grant permission to submit singletons." [E] A19 has nights with one position (3 April 2013, 19 February 2014, 25 February 2015, 6 June 2019, 26 January 2021).

## What follows (advice, not a rule)
Ask the Helpdesk before sending: give the submission_id of the first file, and ask whether the new positions should carry the old name or a new one. Only the owner can do that. Do not send a second file on a guess.

## Sources
- [A] https://docs.minorplanetcenter.net/mpc-ops-docs/astrometry/reporting-observations/
- [B] https://docs.minorplanetcenter.net/mpc-ops-docs/astrometry/discoveries-and-credit/
- [C] https://buttondown.com/MPC_newsletter/archive/newsletter-september-2026/
- [D] https://github.com/IAU-ADES/ADES-Master/blob/master/ADES_Description.pdf
- [E] https://buttondown.com/MPC_newsletter/archive/newsletter-october-2025/ (older than the rule of December 2026 in [I])
- [F] https://docs.minorplanetcenter.net/mpc-ops-docs/identifications/submission-format/
- [G] https://docs.minorplanetcenter.net/mpc-ops-docs/identifications/
- [H] https://docs.minorplanetcenter.net/mpc-ops-docs/observations/near-duplicates/
- [I] https://docs.minorplanetcenter.net/mpc-ops-docs/archival-submissions/how-to-submit-archival-observations/
