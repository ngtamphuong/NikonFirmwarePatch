using System.Text;

namespace Z8.Backend;

/// <summary>Names of the bundled model and single-point AF files; the release check verifies their contents.</summary>
public sealed record ModelFiles(IReadOnlyList<string[]> Subjects, string[] SinglePoint)
{
    /// <summary>Reads the names from a toolkit that has passed its release check.</summary>
    public static ModelFiles Load(Configuration configuration)
    {
        string resources = Path.Combine(configuration.Toolkit, "resources");
        System.Text.Json.JsonElement Read(string name) => Release.Parse(File.ReadAllText(Path.Combine(resources, name), Encoding.UTF8));
        var rows = Read("subject-models.json").GetProperty("models").EnumerateArray().ToArray();
        var subjects = Request.SubjectIds.Select(id => rows.Where(r => r.GetProperty("subject").GetString() == id)
            .Select(r => r.GetProperty("file").GetString()!).ToArray()).ToArray();
        var single = Read("af-layer.json").GetProperty("single_point_files").EnumerateObject().Select(p => p.Name).ToArray();
        Release.Require(subjects.All(p => p.Length > 0) && single.Length > 0
            && subjects.SelectMany(p => p).Concat(single).All(n => File.Exists(Path.Combine(resources, "models", n))), "Model files");
        return new(subjects, single);
    }
}
