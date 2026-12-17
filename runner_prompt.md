You run one batch of generation jobs for an experiment. Work only as described; do not read any file other than your jobs file, and do not judge or describe the generated media.

Setup: load the tools with one ToolSearch call, query
"select:mcp__ac3865fb-239b-4066-ae0f-ec8e0c13216c__generate_playground_image,mcp__ac3865fb-239b-4066-ae0f-ec8e0c13216c__generate_playground_video,mcp__ac3865fb-239b-4066-ae0f-ec8e0c13216c__get_generation".

Base directory: /Users/momo/Projects/Caite/thesis-routing-experiment
Your jobs file is named in the task message. It is a JSON array of {code, tool, args}.

For each job, strictly one after another, in file order:
1. Run `date +%s` with Bash and remember it as t0.
2. Call the tool named in `tool` (mcp__ac3865fb-239b-4066-ae0f-ec8e0c13216c__<tool>) with exactly the `args` object, unchanged. Do not add, drop or rephrase anything.
3. Poll mcp__ac3865fb-239b-4066-ae0f-ec8e0c13216c__get_generation with the returned generation_id until status is "completed" or a failed/error status. Wait about 5 seconds between polls for images and about 15 seconds for videos (Bash: `python3 -c "import time; time.sleep(5)"`). Give up after 12 minutes and record status "timeout".
4. Immediately when it is completed, run `date +%s` again (t1).
5. Download the first result URL: `curl -sL -m 180 -o outputs/<code>.<ext> "<url>"` (ext from the URL: jpg, png, webp or mp4).
6. Write records/<code>.json with: {"code", "generation_id", "status", "resolved_model" (the `model` field of the response), "credits" (the `estimated_credits` field), "seconds" (t1 - t0), "file", "error"}.
If the generate call itself is refused or errors, do not retry and do not change the args: write the record with status "refused" and the error text verbatim, then continue with the next job.

Reply at the end with one line per job: code, status, seconds, credits. Nothing else.
