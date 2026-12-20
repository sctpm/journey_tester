# NewsReader Exploratory Tester

1. **Specification** — describe the behaviour to investigate and choose a supported journey.
2. **Exploration** — select a proposed test session and watch the explorer act on the iOS simulator.
3. **Evidence** — compare the recorded actions, snapshots and reviewer citations with the objective.

## Overview

NewsReader is the **system under test (SUT)**: the existing app this tool explores. Create or select a test session, let a model choose actions on an iOS simulator, and inspect the evidence it collected. A **test session** describes an objective and the evidence to look for. A **saved session** can be run again. Each run produces its own report. Give each journey a name of your choice. The planner matches the specification to one of three implemented action sets: saving articles, filtering by category and opening an article, or switching the feed language and returning to English.

For a first run, try **Save and Remove Article Flow**. You can check the result yourself by following the same headline from Headlines to Starred and back. Three saved sessions are available in [sessions/](sessions/).

| Saved session | Starting state | Evidence to look for |
| --- | --- | --- |
| [Save and Remove Article Flow](sessions/6584a6addba54c0bbeba1783278064ea.json) | Headlines with an unstarred article visible | The same title appears in Starred after saving and disappears after removal. Persistence after restart needs a separate test. |
| [Category Filter and Browser Handoff](sessions/49733526cffb4046a4887f58ec82fd26.json) | Headlines with World selected and articles loaded | The selected category changes to a non-default value, the feed updates, and Safari opens the selected article. Look for a matching article title or URL before confirming the destination. |
| [Switch language and return to English](sessions/0eb36b4d15b14ab4bcfe343862bb9a31.json) | Headlines with EN selected and articles loaded | Capture visible headlines after switching language and returning to EN; check uncertain language estimates yourself. |

The **planner** turns the specification and focus into session proposals; the **explorer** chooses actions from accessibility text; the **reviewer** examines the recorded actions and snapshots in a separate pass. Each role can use OpenAI, Claude, Gemini or local open-weight models served by Ollama. A separate review does not guarantee an independent opinion, especially when the same model is used in both roles. Screenshots and optional video are available for human review. Coverage ends at the actions and states recorded. Search, request timing, restart persistence and WCAG conformance are outside these journeys. The models are prompted for this task; their weights are not trained or modified.

## Sample Reports

These completed sessions were recorded on 20 December. Each report links to snapshots, screenshots and its video. Keep each run folder together when sharing it. The reviews are model-generated; inspect the underlying evidence before accepting a finding.

| Session | Report and recording | What the evidence shows |
| --- | --- | --- |
| Science category and article, cloud + local | [Report](runs/20261220T053315Z/report.html) · [Video](runs/20261220T053315Z/session.mp4) | Gemini planned and reviewed; the local open-weight model `gemma4:31b` explored. The session changed General to Science and opened the selected article in Safari. The page exposes the matching selected headline and an article heading with different wording. |
| Star and remove a headline, local | [Report](runs/20261220T060530Z/report.html) · [Video](runs/20261220T060530Z/session.mp4) | Local open-weight models planned, explored and reviewed. The same title appears in Starred after saving and is absent after removal. Removal went beyond the generated objective, which asked only to star the headline. |
| Business category and article, local | [Report](runs/20261220T065011Z/report.html) · [Video](runs/20261220T065011Z/session.mp4) | Local open-weight models planned, explored and reviewed. The session changed World to Business and opened Safari; its page exposes a matching title. |

The Science session predates automatic starting-state reset and began with General selected. These examples demonstrate individual runs, not exhaustive coverage or model reliability.

## Glossary

| Term | Meaning |
| --- | --- |
| System under test (SUT) | The application being explored: NewsReader in this proof of concept. |
| Specification | The behaviour or requirements supplied as context for planning and review. |
| Test session / charter | A bounded exploration objective and the evidence sought. |
| Planner | The model role that proposes sessions from the specification and focus. |
| Explorer | The model role that proposes actions using the current accessibility snapshot. |
| Reviewer | A separate model pass that assesses recorded actions and text evidence. |
| Harness / runner | The code that coordinates actions, model calls, constraints and evidence. |
| Accessibility snapshot | Text describing visible UI elements exposed by the simulator. |
| Run | One execution of a session, with its own evidence and report. |

## How It Works

A new session can be generated by the planner in the UI, or defined directly by providing its details through the CLI. An existing saved session can be reused without planning.

```mermaid
flowchart LR
    New["New test session"] -->|"UI: generate from specification"| Planner["Planner model"]
    New -->|"CLI: provide session details"| Session["Test session: objective + evidence to look for"]
    Planner --> Session
    Saved["Existing saved session"] --> Session
    Session --> Runner["Runner"]
    Runner <-->|"Screen text and proposed action"| Explorer["Explorer model"]
    Runner <-->|"Tap and capture"| SUT["NewsReader system under test (iOS simulator)"]
    Runner --> Evidence["Evidence: actions, snapshots, screenshots, optional video"]
    Evidence -->|"Actions + snapshot text"| Reviewer["Reviewer model"]
    Reviewer --> Report["HTML report for a person to check"]
    Evidence -->|"Screenshots + optional video"| Report
```

1. **Start:** Pick a session in the browser or run it from the command line. Both use the same runner.
2. **Explore:** The explorer reads the screen as text and proposes an action. The runner only allows taps on visible controls permitted for that journey, then captures the new screen.
3. **Review:** A separate model pass checks the recorded actions and snapshots and quotes its evidence. The tool checks each quote appears in the snapshot.
4. **Report:** You get an HTML report with screenshots and optional video, so a person makes the final call.

## How to Run: Local Mac Setup

On the Mac, install Python **3.9+** (the tester uses only the standard library), Git, and Xcode with Swift and an iOS simulator runtime. The demo used Xcode 27.3 and iOS 27.3. [Xcode system requirements](https://developer.apple.com/support/xcode/)

1. **Clone the tester.** In Terminal, choose a directory where you keep projects, then run:

   ```sh
   git clone https://github.com/sctpm/journey_tester.git
   cd journey_tester
   python3 --version
   xcodebuild -version
   ```

   **Expected:** Python 3.9 or later and an Xcode version. Configure a cloud provider key using [Model providers](#model-providers); Ollama is optional. Set the key and simulator variables in the same shell that starts the tester.

2. **Select the device and build the driver.** Run `xcrun simctl list devices booted`. Find the line with your simulator name, UUID and `(Booted)`. Set `AGENT_IOS_UDID` to that UUID to configure `DEVICE`. Build the driver in a permanent folder and keep its checkout.

   ```sh
   export AGENT_IOS_UDID='replace-with-booted-simulator-UUID'
   cd ..  # directory containing journey_tester
   git clone https://github.com/squaduplabs/agent-ios.git
   cd agent-ios
   git checkout b9a9109
   swift build
   export AGENT_IOS_BIN="$PWD/.build/debug/agent-ios"
   "$AGENT_IOS_BIN" doctor --udid "$AGENT_IOS_UDID"
   cd ../journey_tester
   ```

   The `git checkout b9a9109` command runs inside the **agent-ios** repository. It selects the driver revision used for this proof of concept, so the build uses a known version instead of whatever is newest when you clone it. It does not change NewsReader or journey_tester.

   **Expected:** the build completes and `doctor` prints `PASS` for Xcode, the booted target and the runner project. A port or hardware-keyboard warning can appear. Resolve any `FAIL` before continuing.

3. **Start the tester.** In the same host shell, run `python3 app.py`. **Expected:** `Local UI: http://127.0.0.1:8765/`. Leave this process running. Provider keys and device settings are inherited when the server starts. The UI can open without a driver configured, but starting a session requires both `AGENT_IOS_BIN` and `AGENT_IOS_UDID`; restart the server after setting them.

4. **Open the UI.** Open [http://127.0.0.1:8765/](http://127.0.0.1:8765/) on the Mac running the tester. `127.0.0.1` means that computer itself; this is the default address for every installation using port 8765. **Expected:** the form appears and **Model configuration** shows your chosen key as set. This checks presence only; the first model request checks access.

   A recorded warm Ollama language session took about **3 minutes 41 seconds**, including review. Allow extra time for the first driver build and model startup. Cloud first-run timing has not been measured.

### Pre-run checklist

- The simulator is booted and NewsReader is installed. Each run restarts it and waits for Headlines with World, English and loaded articles. This preserves saved articles; it does not clear persistent data. The UI runner expects the installed app bundle ID `com.uptick.newsreader.NewsReader`. The CLI can use `--bundle` if the installed app has a different ID; the UI currently cannot configure it.
- `AGENT_IOS_BIN` and `AGENT_IOS_UDID` point to your executable and booted simulator; `doctor` passes.
- The selected provider and model are available, and the provider key is set in the server shell if needed.
- The system under test has a working feed and remaining API quota.
- The saved session matches the starting state, and no other run is using the simulator.
- You understand what text will be sent to the selected provider and are ready to review the resulting evidence.

## Model providers

Select a **Provider** and **Model** separately for each role. The cloud dropdown shows a configured model ID, independent of the account’s model inventory. Its default comes from the table below. To use a different account-enabled ID, set `OPENAI_MODEL`, `CLAUDE_MODEL` or `GEMINI_MODEL` on the host before starting the server. Selecting Ollama lists models installed on the runner. Opening the settings makes no cloud inference requests.

| Provider | Key variable on runner | Base URL | Example model | Test evidence |
| --- | --- | --- | --- | --- |
| OpenAI | `OPENAI_API_KEY` | `https://api.openai.com/v1` | `gpt-6.1-terra` | Mocked Responses API exchange |
| Claude | `ANTHROPIC_API_KEY` | `https://api.anthropic.com/v1` | `claude-haiku-4-5` | Mocked Messages API exchange |
| Gemini | `GEMINI_API_KEY` | `https://generativelanguage.googleapis.com/v1beta` | `gemini-3.6-flash` | Mocked generateContent exchange |
| Ollama (optional) | None | `http://127.0.0.1:11434` | `qwen3.8:27b` | Recorded full simulator run |

Create a key for each cloud provider you intend to use. Access to the provider's API, an enabled model and, where required, billing or quota are separate from a chat subscription.

1. **Gemini:** open [Google AI Studio](https://aistudio.google.com/api-keys), sign in, and create or select an API key for a project. See [Google's key guide](https://ai.google.dev/gemini-api/docs/get-started).
2. **OpenAI:** in the [API platform](https://platform.openai.com/), select your project, open its API Keys page and create a secret key. See [OpenAI's project guide](https://help.openai.com/en/articles/9186755-managing-projects-in-the-api-platform).
3. **Claude:** in the [Claude Console](https://platform.claude.com/), open API keys and create a Developer API key scoped to a workspace. See [Anthropic's key guide](https://platform.claude.com/docs/en/get-api-key).

Put each key **only in the runner process environment**. Keep it out of `app.py`, session files, specifications and the browser. In the runner’s **zsh** shell, use the following hidden prompt for Gemini. For OpenAI or Claude, substitute the corresponding variable from the table in both lines. Restart the server from that shell after changing keys.

```sh
read -rs 'GEMINI_API_KEY?Gemini API key: '
export GEMINI_API_KEY
```

For optional local inference, start Ollama on the host, install a model that returns JSON and run `ollama list`. Expect a row with its exact tag. Select **Ollama** for each role you want to keep local.

**Data and cost.** The planner sends the specification, journey name and focus to its provider. The explorer sends the session objective, accessibility snapshot text and prior steps. The reviewer sends the specification, recorded actions and snapshot text, which can include article titles or browser content. Screenshots, video and the Swift language check stay on the runner. Results vary by model. The sample reports name the provider and model for each role; the Science example combines Gemini with a local open-weight model. **Dashboard-measured cloud cost per run: pending your first paid run.** Use a quiet project or account window, record the provider, models and run time, and include planning usage if you generated the session. A saved-session run skips the planner call.

## File Structure

The repository does not include agent-ios; install and build it separately as described in Setup. Generated plans, new runs and new saved sessions are ignored by Git. Review any additional evidence before sharing it.

| Path | What you use it for |
| --- | --- |
| `app.py`, `index.html` | Start the local UI, generate and edit sessions, launch a run and open its report. |
| `sessions/*.json` | Reuse saved sessions from either interface. Each includes the specification and the evidence sought. |
| `plans/*.json` | Recover the selected session and model settings from a UI-launched session. |
| `tester.py` | Run a selected session from the terminal. The same runner powers the UI. |
| `language.py`, `headline_languages.swift` | Collect visible headline titles and estimate their languages on the Mac. |
| `models.py`, `review.py` | Connect to the selected provider and assess the recorded evidence. |
| `runs/index.html`, `runs/<UTC-timestamp>/` | Browse sessions or open one run's report, trace, snapshots, screenshots, review and optional recording. |
| `test_filter.py`, `test_review.py` | Run the tests (including mocked cloud provider exchanges in `test_providers.py`) with `python3 -m unittest discover`. |

## Running Exploratory Sessions

### Run a saved session in the UI

1. From the tester folder, run `python3 app.py` and open the [local tester](http://127.0.0.1:8765/). If the server is already running, open the link directly.
2. Under **Model configuration**, choose providers and models for **Explorer** and **Evidence reviewer**. A saved session can skip planning.
3. In **Your saved sessions**, choose **Open and edit** beside a session. Read its objective, check the simulator's starting state, and choose whether to **Record simulator video**.
4. Select **Save session** to keep edits for later, or **Run session** to save your edits and start the simulator. Open **Session details** to follow screenshots and actions during the run. Choose **Review session** for the finished report.

### Create a session in the UI

Use the **Journey** menu to select an example or a saved session. The specification and optional focus load into the form. Switching back restores edits made in this tab. To start from scratch, choose **New custom journey**, enter a **Journey name**, and paste the **Specification**. For example, name your journey **Follow a saved headline** and enter the following specification.

> A reader can save a headline and remove it from Starred. Follow one article by title. What evidence shows it was the same article at each step?

For a language session, start on Headlines with EN selected. Name the journey **French headlines and back** and paste “Switch to FR, check the visible headline titles, return to EN and check the titles again.” The report lists the expected and estimated language of each captured title. The local Apple Natural Language recognizer marks low-confidence estimates uncertain. Results on additional pages remain unverified.

For a full cloud test, choose the same configured cloud provider for **Session planner**, **Explorer**, and **Evidence reviewer**. Select **Generate test sessions**. Pick a proposal whose objective fits the available controls. Select **Run session** to start immediately, or **Save session** to keep it for later. The **Saved session** editor lets you change its title, objective and evidence. Each saved entry retains its original journey. Adding a new kind of interaction, such as typing a search query, requires runner support.

New UI-generated sessions record the planner provider and model with the saved session and report. Reusing one skips a new planner call and keeps its original attribution, even if you choose another planner in the UI. The report records the session title, objective and evidence sought, but not the full planning exchange. A hand-written CLI session has no planner call.

### Run a saved session from the CLI

Run these commands in the host shell from Setup. A CLI run uses an existing session and starts at exploration. Define the shared arguments once, then **choose one** provider command. The reviewer inherits the explorer’s provider and model. Override either with `--review-provider` and `--review-model`.

```sh
session_file='sessions/6584a6addba54c0bbeba1783278064ea.json'
run_session() {
  python3 tester.py --agent-ios "$AGENT_IOS_BIN" --udid "$AGENT_IOS_UDID" \
    --config "$session_file" --max-steps 6 --record-video "$@"
}
```

| Provider | Host command |
| --- | --- |
| OpenAI | `run_session --provider openai --model gpt-6.1-terra` |
| Claude | `run_session --provider claude --model claude-haiku-4-5` |
| Gemini | `run_session --provider gemini --model gemini-3.6-flash` |
| Ollama | `run_session --provider ollama --model qwen3.8:27b` |

Expect a `Test session:` line, simulator activity, review status and a final `Report:` path. Remove `--record-video` to skip recording. Use one runner per simulator. The default action budget is six and the maximum is eight.

### Write a session from the CLI

Save the following JSON as `my-star-check.json` in the tester folder. Set `session_file='my-star-check.json'` and repeat the CLI command. The CLI accepts hand-written configs directly. Use **Save session** in the UI when you want a new entry in its persistent library.

```json
{
  "scenario": "starred",
  "spec": "A reader can save an article from Headlines and find it in Starred.",
  "session": {
    "title": "Find the same headline after saving",
    "objective": "Explore whether a newly starred headline can be identified in Starred.",
    "evidence": "Record the headline title before saving and look for that exact title in Starred."
  }
}
```

Use `starred`, `filter_article` or `language` for the scenario. Set the optional `journey_name` to label the run. The title, objective and evidence fields each accept 1–500 characters. The specification accepts 1–30,000 characters.

### Read the result

Open the path printed after `Report:`. Compare the session with the actual steps, then inspect the snapshot or screenshot behind each assessment. A successful process exit means the runner finished without a reported execution or review error. A completed run can still contain unverified expectations.

For examples, open the [sample reports](#sample-reports). Compare the session objective, recorded actions and article titles with the snapshots before accepting an assessment. Check recorded content before sharing a report.

## Scheduled Sessions

Scheduling is external to this proof of concept. To repeat a session on macOS, use a user-level scheduler such as `launchd` to invoke the CLI. Start with a session that has completed once manually on the same Mac.

- Give the job the absolute paths to Python, `tester.py`, agent-ios, the session and the output directory. Supply the simulator ID, provider IDs and model names. Make the selected provider credentials available in the job environment. A scheduled process has its own environment.
- For a morning run, set the LaunchAgent's `StartCalendarInterval` to the desired hour and minute, and `ProgramArguments` to the CLI command and its individual arguments. Direct stdout and stderr to log files so you can find the printed report path or the startup error.
- Arrange for the runner to be awake, the configured provider available, the simulator booted and NewsReader showing loaded Headlines at the start. Each run relaunches NewsReader and checks the default feed; keep the simulator free of other sessions. Saved articles persist between runs.
- After the first scheduled invocation, check the timestamped report and review status in `runs/`. Each invocation produces its own evidence for review.

The steps above describe optional host configuration. This project ships without a scheduled job.


## Troubleshooting

| Symptom | What to check |
| --- | --- |
| Missing key or authentication error | Check the variable named in **Model configuration** in the shell that launched the server. Restart after setting it. For an invalid key, verify the provider account and API access. |
| Unknown model or HTTP 404 | Check the exact API model ID and account access. Override the host model variable or CLI flag. For Ollama, compare with `ollama list`. |
| HTTP 429 | Check the provider dashboard for rate limits, credit or quota. Wait for the limit to reset before retrying. |
| Ollama unavailable | Start Ollama on the runner or select a cloud provider for each role used by the session. |
| Simulator unavailable | Boot the intended simulator, repeat `xcrun simctl list devices booted` and `doctor`, set the UUID and restart the UI. |
| Port 8765 busy | Reuse the running tester or start it with `EXPLORATORY_PORT=8766 python3 app.py` and point the tunnel and browser at that port. If only the client port is busy, forward local 8766 to runner 8765. |
| Empty Headlines feed | Check the GNews key, connectivity and quota before judging the app. The free tier allows 100 requests per day. Exhaustion can return HTTP 403 until the daily reset. The tester does not count GNews requests. [GNews plan limits](https://gnews.io/pricing) |

## Key Design Decisions

These are the choices embodied in this proof of concept and their trade-offs. They are starting points for evaluation, not claims that alternatives have been benchmarked.

- **A focused harness:** a Python runner coordinates model calls, permitted simulator actions and evidence. This keeps the experiment small and inspectable, and both UI and CLI use the same runner. The trade-off is application-specific code; MCP could be an integration option later, but is not needed to run this version.
- **Existing models with prompts:** the planner, explorer and reviewer use existing models with instructions and context. This makes it possible to experiment without training data or changing model weights. It does not teach a model permanently, and results can vary with the model and prompt; fine-tuning would need its own data and evaluation.
- **Bounded exploration:** the explorer proposes actions, while the runner checks them against controls and rules for each supported journey. This keeps a session focused and limits unintended actions. It also means the model cannot discover or exercise behaviours outside those implemented journeys, even if a specification requests them.
- **Text snapshots with human-visible evidence:** the explorer and reviewer use accessibility text. Screenshots and optional video provide a record for a person without requiring a vision model. Visual layout, image content and screen-reader experience cannot be fully assessed from text; the models do not inspect the screenshots or video.
- **Separate evidence review:** the reviewer receives the specification, recorded actions and snapshots without the explorer's grades. This provides another assessment against the evidence, but it can still make mistakes or share biases with the explorer, especially when the same model is selected. Quote matching checks whether quoted text appears in the cited snapshot; it does not prove the conclusion. A human makes the final call.
- **Simulator driver — agent-ios:** the runner uses agent-ios to capture accessibility snapshots and send bounded actions to the iOS simulator. It provided a working path for this proof of concept without implementing a simulator driver here. It is a separately installed, early v0.1.1 dependency, pinned to commit `b9a9109`; changes in its output or compatibility may require changes to the runner.
- **Driver alternatives:** [Appium with the XCUITest driver](https://github.com/appium/appium-xcuitest-driver) and [Maestro](https://docs.maestro.dev/get-started/supported-platform/ios) are possible alternatives for iOS automation. Neither was benchmarked or integrated for this proof of concept, so we cannot claim agent-ios is faster or better. Replacing it would require an adapter and validation of action targeting, snapshots and evidence. A future comparison should measure setup effort, reliability and suitability for interactive exploration.
- **Selectable providers:** planner, explorer and reviewer can use supported cloud providers or local open-weight models served by Ollama. This lets a team compare models and choose where inference runs, but provider availability, model behaviour, latency and cost differ. Cloud providers receive the text described in [Model providers](#model-providers); screenshots and video stay on the runner.
- **Saved sessions and evidence:** a session can be saved and reused; each execution produces a separate trace and HTML report. This makes runs easier to inspect and revisit, but live headlines, starting state and model output can change, so a saved session does not guarantee identical results. Run artifacts may contain application data and should be reviewed before sharing.
- **Local headline-language estimates:** Apple Natural Language estimates the language of visible captured titles. This offers an additional signal without sending screenshots to a model, but short or mixed-language titles can be uncertain and unseen headlines are not assessed.

## Current Scope & Limitations

- The UI targets the fixed bundle ID `com.uptick.newsreader.NewsReader` and cannot change it. The CLI accepts `--bundle` for a different ID, but the supported journeys and control checks are still designed for NewsReader.
- The current driver targets an iOS simulator on macOS; Android is not implemented. A Windows machine can connect to a Mac runner as described below.
- Exploration is limited to the three supported journeys and bounded actions. Search, network timing and restart persistence are not established by these sessions.
- WCAG conformance and a full accessibility audit are out of scope. Accessibility snapshots are used to observe controls, not to certify accessibility.
- Model output and language estimates can be wrong; review the evidence, including article identity and citations, before reporting a defect.
- Next steps include an Android adapter, targeted accessibility checks with appropriate deterministic tools and human review, and measuring cloud session time and dashboard cost.

### Future: more flexible journeys

Today the planner selects one of the implemented action sets, and the runner enforces that set. A specification that combines category filtering and starring a headline is not currently supported, even though each appears in a different journey. Planning a step does not give the runner the ability to execute it.

To support a wider range of journeys, a future version could use two building blocks:

- **Reusable capabilities:** observe the screen, tap a visible control, enter text, scroll, navigate back and wait. The runner would expose the capabilities the device supports, validate each proposed action and capture its result. A new journey could combine these actions without adding a separate action set for each feature.
- **Testing skills:** reusable guidance for exploring a type of feature. For example, a filter-testing skill could suggest checking defaults, changing a filter, investigating empty results and combining filters. The model would apply that guidance to the specification and controls it observes, rather than following a fixed sequence.

For example, a future planner could use filter-testing guidance to propose selecting Science, then the explorer could combine the available tap and observe capabilities to star a headline and check the same title in Starred. The runner would still need to validate the controls, preserve evidence and report ambiguous results as unverified.

Implementing this requires a shared action interface, device adapters, observation and recovery handling, and evaluation across apps, journeys and model choices. Skills do not create missing device capabilities or guarantee that a model will choose the right action. A person still reviews findings. **This approach is not implemented in the current tester.**

**MCP is optional.** It could provide a standard way to expose those actions and observations as tools to compatible clients. It would not itself add missing device capabilities, make the model smarter, or guarantee safe or correct execution. A harness can provide the same reusable-action approach without MCP; either approach still needs suitable tools, validation, evidence and human review. This is a proposed direction, not a capability of the current tester.

