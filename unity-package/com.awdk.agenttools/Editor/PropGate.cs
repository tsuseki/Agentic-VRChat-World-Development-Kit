using System;
using System.Collections;
using System.IO;
using System.Text;

namespace AWDK.AgentTools
{
    /// <summary>
    /// Runs the seven measured prop checks on one root in one job: MeshScan, ContactSweep, OverhangCheck, ParticleAudit,
    /// UnlitPropAudit, GeneratedMeshCensus, JointCheck. Each writes its TSV into outDir; the totals go to
    /// propgate_summary.tsv. Read-only. Only a report ending "CHECKS=7 FINDINGS=n BLOCKERS=n COMPLETE" covers all seven.
    /// </summary>
    public static class PropGate
    {
        public const string Kind = "PropGate";
        public const string SummaryFile = "propgate_summary.tsv";

        /// <summary>rootPath: hierarchy path(s) separated by ';', null = whole scene. supportRoots: what props may rest on, null = whole scene.</summary>
        public static string Start(string rootPath, string outDir, string supportRoots = null)
        {
            var err = Prepare(rootPath, outDir, supportRoots, out var checks, out string file);
            if (err != null) return "ERROR " + err;
            JobRunner.Start(Kind, job => Run(job, checks, file));
            return string.Format(Util.Inv, "STARTED PropGate root={0} out={1}; poll PropGate.Status() until the last line ends with COMPLETE",
                checks[0].RootPath ?? "<all>", file);
        }

        public static string Status() => JobRunner.Status(Kind);
        public static string Cancel() => JobRunner.Cancel(Kind);

        public static string RunBlocking(string rootPath, string outDir, string supportRoots = null, double maxSeconds = 900)
        {
            var err = Prepare(rootPath, outDir, supportRoots, out var checks, out string file);
            return err != null ? "ERROR " + err : JobRunner.RunBlocking(JobRunner.Create(Kind, job => Run(job, checks, file)), maxSeconds);
        }

        static string Prepare(string rootPath, string outDir, string supportRoots, out GateCheck[] checks, out string file)
        {
            file = null;
            checks = new GateCheck[]
            {
                new MeshScanCheck(), new ContactCheck(supportRoots, 0.01f, 0.02f, 0.6f), new OverhangWork(supportRoots, 0.05f, 0.10f),
                new ParticleCheck(0.5f, 2f, 0.02f), new UnlitCheck(), new CensusCheck(), new JointWork(),
            };
            Gate.Roots(supportRoots, out string err);
            if (err != null) return "supportRoots: " + err;
            foreach (var c in checks)
            {
                err = c.Init(rootPath, outDir);
                if (err != null) return err;
            }
            file = Path.Combine(Util.OutDir(outDir), SummaryFile);
            return null;
        }

        static IEnumerator Run(AgentJob job, GateCheck[] checks, string file)
        {
            job.PartialReport = why => Report(checks, file, "PARTIAL (" + why + ")");
            foreach (var c in checks)
            {
                var body = c.Body(job);
                while (true)
                {
                    bool more;
                    try { more = body.MoveNext(); }
                    catch (Exception e) { c.State = "ERROR " + e.Message.Replace('\t', ' ').Replace('\n', ' '); break; }
                    if (!more) break;
                    yield return body.Current;
                }
            }
            job.Result = Report(checks, file, "COMPLETE");
        }

        static string Report(GateCheck[] checks, string file, string ending)
        {
            var tsv = new StringBuilder("check\tstate\tfindings\tblockers\trows\tseconds\tfile\tcounts\n");
            var text = new StringBuilder();
            int findings = 0, blockers = 0, complete = 0;
            foreach (var c in checks)
            {
                findings += c.Findings; blockers += c.Blockers;
                if (c.State == "COMPLETE") complete++;
                else if (ending == "COMPLETE") ending = "INCOMPLETE (" + c.Kind + ": " + c.State + ")";
                tsv.Append(string.Format(Util.Inv, "{0}\t{1}\t{2}\t{3}\t{4}\t{5:0.0}\t{6}\t{7}\n",
                    c.Kind, c.State, c.Findings, c.Blockers, c.Rows, c.Seconds, c.State == "COMPLETE" ? c.FilePath : "", c.Counts));
                text.AppendLine(c.Line(c.State));
            }
            File.WriteAllText(file, tsv.ToString());
            text.Append(string.Format(Util.Inv, "PROPGATE root={0} file={1} CHECKS={2} FINDINGS={3} BLOCKERS={4} {5}",
                checks[0].RootPath ?? "<all>", file, complete, findings, blockers, ending));
            return text.ToString();
        }
    }
}
