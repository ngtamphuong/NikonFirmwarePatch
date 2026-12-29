using System.IO;
using Z8.Backend;
using System.Text.RegularExpressions;

namespace Z8;

internal enum Input { Empty, Checking, Invalid, Valid }
internal enum Flow { Closed, Confirm, Running, Cancelled, Failed, Success }

internal sealed class Session
{
    readonly Dictionary<string,(int Mask,int Subjects,int Af)> history = new();
    public Input File { get; set; }
    public int Mask { get; private set; } = 15;   // everything is on unless turned off
    public int Focus { get; private set; }
    public Release? Kit { get; set; }

    // Subject detection and AF; what is off keeps Nikon's models and logic.
    public static readonly string[] SubjectNames = ["People", "Animals", "Birds", "Vehicles", "Airplanes"];
    public static readonly string[] AfNames = ["Subject detection in Single-point AF", "Steadier subject tracking", "Bird AF Boost"];
    public const int Birds = 2, BirdBoost = 2;          // both replace the bird detection, so only one can be on
    const int DefaultAf = 3;                     // Bird AF Boost is opt-in
    public int SubjectMask { get; private set; } = (1 << SubjectNames.Length) - 1;
    public int AfMask { get; private set; } = DefaultAf;
    public ModelFiles? Models { get; set; }
    public bool HasSubject(int i) => (SubjectMask & (1 << i)) != 0;
    public bool HasAf(int i) => (AfMask & (1 << i)) != 0;
    public void SetSubject(int i, bool on)
    {
        SubjectMask = on ? SubjectMask | (1 << i) : SubjectMask & ~(1 << i);
        if (on && i == Birds) AfMask &= ~(1 << BirdBoost);
    }
    public void SetAf(int i, bool on)
    {
        AfMask = on ? AfMask | (1 << i) : AfMask & ~(1 << i);
        if (on && i == BirdBoost) SubjectMask &= ~(1 << Birds);
    }
    public void AllAf(bool select) { SubjectMask = select ? (1 << SubjectNames.Length) - 1 : 0; AfMask = select ? DefaultAf : 0; }
    public string AfText => string.Join(T(", "), SubjectNames.Where((_, i) => HasSubject(i))
        .Concat(AfNames.Where((_, i) => HasAf(i))).Select(n => T(n)));

    public string PathName { get; set; } = "";
    public Inspection? Facts { get; set; }
    public Request? Frozen { get; private set; }
    public bool ToolkitOk => Kit != null;
    public string Version { get; set; } = "05.10";
    public string Tag { get; set; } = "p0";
    public string Folder { get; set; } = "";
    public bool Advanced { get; set; }
    public bool Reduced { get; set; } = MotionPreference.Read() == true;
    public Flow Stage { get; private set; }
    public bool Acknowledged { get; set; }
    public int StepIndex { get; set; }
    public bool ValidVersion => Regex.IsMatch(Version, @"\A[0-9]{2}\.[0-9]{2}\z");
    public bool ValidTag => Regex.IsMatch(Tag, @"\A[a-z][0-9]\z");
    public bool ExportReady => ValidVersion && ValidTag && Path.IsPathFullyQualified(Folder) && Directory.Exists(Folder);
    public bool CanBuild => ToolkitOk && File == Input.Valid && Count != 0 && ExportReady
        && (Facts?.Valid == true);
    public bool CanStart => CanBuild && Acknowledged && Stage == Flow.Confirm && Frozen == Snapshot();
    public IEnumerable<int> Selected => Enumerable.Range(0,4).Where(Has);
    public bool Has(int i) => (Mask & (1 << i)) != 0;
    public int Count => Selected.Count();
    public int Limits => Selected.Sum(i => Catalog.Groups[i].Limits.Length);
    public string Names => string.Join(T(", "), Selected.Select(i => Catalog.Groups[i].Name.Value));
    public string Identity => (ValidVersion ? Version : "NN.NN") + "." + Tag;
    public string Filename => $"Z_8_{(ValidVersion ? Version.Replace(".", "") : "NNNN")}.bin";
    public string FolderName => $"Z8-{Identity}" + (Count == 0 ? "" : "-" + string.Join("+",Selected.Select(i => Catalog.Tokens[i]))
        + (SubjectMask == 0 && AfMask == 0 ? "" : "+af"));
    public string Destination => Folder.TrimEnd('\\') + "\\" + FolderName;
    public bool Reused => Count != 0 && history.TryGetValue(Identity, out var earlier) && earlier != (Mask, SubjectMask, AfMask);
    public string Readiness => !ToolkitOk ? T("Unavailable")
        : File != Input.Valid ? T("Add the original C 3.11 firmware to begin")
        : Count == 0 ? T("Select at least one feature group")
        : !ValidVersion || !ValidTag ? T("Enter the version and internal tag")
        : Folder.Length == 0 ? T("Choose an export location")
        : !CanBuild ? T("Choose an export location") : T("Ready: %lld groups → %@",Count, Filename);

    public void Inspect(int i) => Focus = i;
    public void Toggle(int i) { Mask ^= 1 << i; Inspect(i); }
    public void All(bool select) => Mask = select ? 15 : 0;
    Request Snapshot() => new(PathName, Mask, Version, Tag, Destination,
        SubjectMask, AfMask);
    public void Close() { Frozen = null; Acknowledged = false; Stage = Flow.Closed; }
    public void Confirm()
    {
        if (!CanBuild || Stage != Flow.Closed) return;
        Frozen = Snapshot();
        Acknowledged = false;
        Stage = Flow.Confirm;
    }
    public void Start()
    {
        if (!CanStart) return;
        Stage = Flow.Running;
        StepIndex = 0;
    }
    public void Finish(Outcome outcome)
    {
        if (Stage != Flow.Running) throw new InvalidOperationException();
        Stage = outcome.Failure is {} error ? error.Cancelled ? Flow.Cancelled : Flow.Failed : Flow.Success;
        if (outcome.Result is {} result) history[result.Request.Identity] = (result.Request.Mask, result.Request.SubjectMask, result.Request.AfMask);
        if (outcome.Blocked || outcome.Failure?.Cause is SetupException) Kit = null;
        if (outcome.Failure is { Step: Phase.Input, Cancelled: false, Cause: not OutputExistsException and not TimeoutException })
        {
            File = Input.Invalid;
            Facts = null;
        }
    }
}
