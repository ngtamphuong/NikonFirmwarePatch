using System.Text;

namespace Z8.Backend;

/// <summary>Names of the bundled model, single-point AF and Bird AF Boost files; the release check verifies their contents.</summary>
public sealed record ModelFiles(IReadOnlyList<string[]> Subjects, string[] SinglePoint, string[] BirdBoost)
{
    /// <summary>Reads the names from a toolkit that has passed its release check.</summary>
    public static ModelFiles Load(Configuration configuration)
    {
        string resources = Path.Combine(configuration.Toolkit, "resources");
        System.Text.Json.JsonElement Read(string name) => Release.Parse(File.ReadAllText(Path.Combine(resources, name), Encoding.UTF8));
        var rows = Read("subject-models.json").GetProperty("models").EnumerateArray().ToArray();
        var subjects = Request.SubjectIds.Select(id => rows.Where(r => r.GetProperty("subject").GetString() == id)
            .Select(r => r.GetProperty("file").GetString()!).ToArray()).ToArray();
        var layer = Read("af-layer.json");
        string[] Names(string key) => layer.GetProperty(key).EnumerateObject().Select(p => p.Name).ToArray();
        string[] single = Names("single_point_files"), boost = Names("bird_boost_files");
        Release.Require(subjects.All(p => p.Length > 0) && single.Length > 0 && boost.Length > 0
            && subjects.SelectMany(p => p).Concat(single).Concat(boost).All(n => File.Exists(Path.Combine(resources, "models", n))), "Model files");
        return new(subjects, single, boost);
    }
}
