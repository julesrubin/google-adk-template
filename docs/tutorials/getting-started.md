# Getting started: run the agent and change what it knows about you

> **ADK 2 (`main`)** · Same page for ADK 1: [`v1`](https://github.com/julesrubin/google-adk-template/blob/v1/docs/tutorials/getting-started.md) · What differs: [ADK 1 vs ADK 2](../explanation/adk1-vs-adk2.md)

In this tutorial we will install the template, talk to the agent in the dev UI, watch what it logs, and change the session state it reads. It takes about fifteen minutes. We won't explain the design here; each step links to where it is explained.

You need Python 3.12+, [UV](https://github.com/astral-sh/uv), [just](https://github.com/casey/just) and a Google Cloud project with Vertex AI enabled.

## 1. Install

From the repository root:

```bash
just install
cp .env.example .env
```

Open `.env` and set your project:

```bash
GOOGLE_GENAI_USE_ENTERPRISE=true
GOOGLE_CLOUD_PROJECT=<your-project-id>
GOOGLE_CLOUD_LOCATION=global
```

`global` matters: the default model is not served from regional locations such as `us-central1`.

Then log in so the app can call Gemini:

```bash
gcloud auth application-default login
```

## 2. Run the dev server

```bash
just api
```

We should see the server start on port 8000. Open <http://127.0.0.1:8000>, select `template_agent` in the agent selector and start a new session.

## 3. Ask a math question

Type:

> what is 2 plus 3

The agent answers with a sentence that greets **Axel** and gives the result 5. Axel is not something we typed: the dev UI seeded the session from `src/app/components/agents/template_agent/initial_state.json`. We will change it in a moment.

Now look at the terminal where `just api` is running. Among the lines, we should see:

```
[agent:classifier] classified as: math
[agent:calculator_agent] operation: add
```

Those lines come from two small callbacks, each attached to one agent. (The calculator's operands are not logged: they are user data, so they only appear at `DEBUG`.)

## 4. Ask for the time

Start a new session and type:

> what time is it

The answer is in Paris time (CET or CEST), not UTC. The time agent read `user:timezone` from the seeded state, and the terminal shows `[agent:time_agent] default timezone: Europe/Paris`.

## 5. Ask something the agent cannot do

In another new session, type:

> tell me a joke

The agent politely says it only handles math or current-time questions. This request took a different route through the graph: the classifier chose `unknown`, and a plain Python function (no model) wrote the answer.

## 6. Change what it knows about you

Open `src/app/components/agents/template_agent/initial_state.json`. It holds three keys; change the name and the timezone:

```json
{
  "user:name": "<your first name>",
  "user:pets": ["Ada", "Spooky"],
  "user:timezone": "America/New_York"
}
```

(`user:pets` is a list, to show that seeded state is not limited to strings. No prompt reads it yet.)

Save, start a **new** session in the dev UI (the file is re-read for every new session; no restart needed) and ask both questions again. The agent now greets you by name, and the time is New York's.

## 7. Run the tests

```bash
just test
```

We should see all tests pass, with no network access: the tests run the real agent against a scripted fake model.

## What we did

We ran a workflow made of a classifier, a router, two specialists and a formatter; saw agent-specific callbacks log what only one agent knows; and changed per-user prompt context through session state.

## Where to go next

- To understand the design: [About the architecture](../explanation/architecture.md), [About prompts](../explanation/prompts.md).
- To change something: the [how-to guides](../README.md#how-to-guides), starting with [How to write a prompt](../how-to/write-a-prompt.md).
- To look something up: [Configuration](../reference/configuration.md), [Project structure](../reference/project-structure.md).
