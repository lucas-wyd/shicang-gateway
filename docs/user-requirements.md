# User Requirements

Define the purpose, audience, and capabilities before building software. Consider, as a user, what retrieval would be useful and what is wrong with the existing search.

## Purpose and current problem

Shicang is a convenient place to store bookmarks and resources, but I rarely open the website to look through individual bookmarks after saving them. The most practical time to look them up is when I have a rough idea or need and want my bookmarks to provide useful, relevant resources.

The current search uses MiniSearch in the Shicang frontend and works well mainly for keyword matching. Changing the wording can produce completely different search results.

## Proposed gateway

This problem inspired me to build shicang-gateway, a retrieval tool for agents. In Tier 1, the gateway receives input from an agent specifying what the user is looking for, searches and ranks the most relevant bookmarks, and returns them with numerical evidence.

In Tier 2, the gateway would become a middle layer between the agent and Shicang. Only write requests that comply with specific rules would be allowed to take effect. Successful INSERT and UPDATE operations would also return a recommendation list of possible connections to other bookmarks with shared characteristics.

## Scope

### Tier 1

**Do:**

- Learn concepts and tools.

- Implement a locally runnable v1 of the retrieval gateway.

- Perform tests and experiments.

- Deploy it for real-life use.

**Don't:**

- Start thinking about the write gateway too early.

- Ask AI to generate test bookmarks, as they would not come from real life.

- Focus on a GUI or other visual design.

- Spend too much time studying concepts; learn through hands-on practice.

### Tier 2

**Do:**

- Add a local gateway for write review, permission, and suggested connections.

- Perform more tests and experiments.

- If suitable, migrate the gateway to a server.

**Don't:**

- Make the GUI first.

- Put the gateway into use between Shicang and the user before it is fully tested and verified.

- Talk about it in interviews or on a résumé before being fully prepared.

## User stories

- **Answerable retrieval:** As a user, I want to retrieve relevant bookmarks from Shicang after sending a task request through the gateway, so that I can find useful resources for my task.

- **Unanswerable refusal:** As a user, I want to receive a refusal message if the gateway evaluates that no bookmark is relevant to my task request, so that I know it found no closely relevant bookmark.

- **Per-stage on/off evaluation:** As a developer, I want to turn individual stages of the retrieval gateway on or off for separate evaluation, so that I can see each stage's role and effect in the experiment results.

- **Unavailable host inference service:** As a user, I want to receive a failure message when the host inference service is unavailable, so that I know the service caused the failure rather than my request.

## Likely failure cases

- The gateway does not understand slang or abbreviations and returns the wrong output.

- The gateway receives input that does not provide mandatory information, such as search content or a topic.

- The model is too slow due to local MacBook CPU limitations, and the request exceeds the time limit.

- A newly added Shicang bookmark has an invalid format that the model does not recognise, resulting in an error.

- The database snapshot is lost, and the model always returns an unanswerable refusal.
