# Getting started: run the agent and change its prompt

> **ADK 1 (`v1`)** · Same page for ADK 2: [`main`](https://github.com/julesrubin/google-adk-template/blob/main/docs/tutorials/getting-started.md) · What differs: [ADK 1 vs ADK 2](../explanation/adk1-vs-adk2.md)

In this tutorial we will install the template, talk to the agent in the dev UI, watch what it logs, and change its prompt. It takes about fifteen minutes. We won't explain the design here; each step links to where it is explained.

You need Python 3.12+, [UV](https://github.com/astral-sh/uv), [just](https://github.com/casey/just) and a Google Cloud project with Vertex AI enabled.

## 1. Install

From the repository root:

```bash
just install
cp .env.example .env
```

Open `.env` and set your project:

```bash
GOOGLE_GENAI_USE_VERTEXAI=true
GOOGLE_CLOUD_PROJECT=<your-project-id>
GOOGLE_CLOUD_LOCATION=us-central1
```

Then log in so the app can call Gemini:

```bash
gcloud auth application-default login
```

## 2. Run the dev server

```bash
just api
```

We should see the server start on port 8000. Open <http://127.0.0.1:8000>, select `root` in the agent selector (ADK names the application after the agent folder) and start a new session.

## 3. Ask a math question

Type:

> what is 2 plus 3

The agent answers that the result is 5. Now look at the terminal where `just api` is running. Among the lines, we should see the agent's callbacks and the tool call:

```
before_agent.log_agent_start: Agent 'template_agent' execution starting
tool_callbacks.log_before_tool: Tool 'calculate' called with args: {...}
tool_callbacks.log_after_tool: Tool 'calculate' completed
after_agent.log_agent_end: Agent 'template_agent' execution completed
```

The agent decided by itself to call the `calculate` tool, and the four lines come from four small callbacks attached to it.

## 4. Ask for the time

Start a new session and type:

> what time is it in Europe/Paris

The agent answers with a time labelled **UTC**, even though we asked for Paris. That is not a mistake in the model: the demo time service always returns UTC time and only echoes the zone we asked for. It is a documented simplification, there to show the layering rather than time zones ([About services and tools](../explanation/services-and-tools.md#the-time-service-is-a-simplification)).

## 5. Change the prompt

Open `src/app/instructions/templates/agent_instruction.j2` and add a line at the end:

```
Always answer in French.
```

The prompt is read once, when the server starts, so **restart `just api`**. Start a new session and ask again:

> what is 2 plus 3

The answer is now in French ("2 plus 3 égale 5."). Remove the line to go back.

## 6. Run the tests

```bash
just test
```

We should see all 159 tests pass, with no network access.

## What we did

We ran an agent that picks its own tools, saw callbacks log what it does, and changed its behaviour by editing a prompt template.

## Where to go next

- To understand the design: [About the architecture](../explanation/architecture.md), [About prompts](../explanation/prompts.md).
- To change something: the [how-to guides](../README.md#how-to-guides), starting with [How to add a tool](../how-to/add-a-tool.md).
- To look something up: [Configuration](../reference/configuration.md), [Project structure](../reference/project-structure.md).
- To see how this version differs from ADK 2: [ADK 1 vs ADK 2](../explanation/adk1-vs-adk2.md).
