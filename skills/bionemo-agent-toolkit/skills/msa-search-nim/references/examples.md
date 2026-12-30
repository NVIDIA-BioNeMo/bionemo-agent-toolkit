# MSA-Search Examples

Review these examples as guidance. A deployment can occupy about 1.4 TB,
download large files, persist registry credentials and launch containers.
Verify explicit approval for the resources, files and GPU use before any
deployment. Verify separately which data may be transmitted to a service.

## Fast Local Deployment (recommended)

When deploying the MSA-Search NIM locally for a paired/complex workflow, prefer the fast
path: download only the UniRef30 database in parallel, then launch against it. A plain
`docker run` uses the NIM's built-in downloader (>80 min for UniRef30); the parallel path
is ~14 min. Example prompt:

> Deploy the MSA-Search NIM locally using the fast path: download only the UniRef30
> database (`databases:uniref30` profile) in parallel with aria2c, then start the NIM
> against those files with `NIM_MODEL_NAME`. Look up the current profile hash with
> `list-model-profiles` rather than hardcoding it. If the endpoint is already running with
> the database loaded, skip the redeploy. Then run a paired MSA search for chains A and B
> using `Uniref30_2302` only.

See [Local Docker](../SKILL.md#local-docker) for the deployment example.

## Request examples

- [Standard MSA](../SKILL.md#standard-msa-request) contains the hosted
  command and the live HTTP example. Hosted use sends the sequence to
  NVIDIA. Approval should cover the client's retry and private artifacts.
- [Paired MSA](../SKILL.md#paired-msa-request) sets a destination and
  constructs a payload in memory. No request is sent.
- [Local template search](../SKILL.md#local-template-search) also only
  prepares data. A loopback URL in a payload example is not a service probe.

## File export

The [export example](../SKILL.md#save-outputs) processes a previous result
and can create multiple files. Only write approved results in the selected
private directory. Treat response fields as untrusted and check for
missing outputs before reporting success.
