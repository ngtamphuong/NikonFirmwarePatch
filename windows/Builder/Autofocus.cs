using Z8.Backend;

namespace Z8;

public partial class MainWindow
{
    static readonly string[] AfSummaries=["Adds subject detection to","Designed to stay on"];
    TextBlock afWarning=null!;

    void DrawAutofocus()
    {
        var rows=Stack(Txt(Sentence("Optional. A subject"),12.5,"Muted").Space(0,8));
        var pins=State.Models;
        for(int i=0;i<Session.SubjectNames.Length;i++)
        {
            int index=i;
            var files=pins?.Subjects[i] ?? [];
            rows.Children.Add(AfRow("Subject"+i,T(Session.SubjectNames[i]),string.Join(" · ",files),true,
                ()=>State.HasSubject(index),on=>State.SetSubject(index,on)));
        }
        rows.Children.Add(Rule(8));
        for(int i=0;i<Session.AfNames.Length;i++)
        {
            int index=i;
            rows.Children.Add(AfRow("Af"+i,T(Session.AfNames[i]),Sentence(AfSummaries[i]),false,
                ()=>State.HasAf(index),on=>State.SetAf(index,on)));
        }
        rows.Children.Add(Rule(8));
        rows.Children.Add(Txt(Sentence("The files are included"),12.5,"Muted"));
        rows.Children.Add(Row(WebLink(T("Models: YCX81, CC BY-NC-SA 4.0"),"https://github.com/YCX81/expeed7-models"),
            WebLink(T("Single-point AF: South-Bridge, GPL-3.0"),"https://github.com/South-Bridge/z8-single-point-subject-detection").Space(left:16)).Space(6));
        afWarning=Txt("⚠  "+Sentence("The AF options have only"),12.5,"Orange").Space(8);
        rows.Children.Add(afWarning);
        AfBox.Child=rows;
        SyncAutofocus();
    }

    StackPanel AfRow(string id,string title,string detail,bool mono,Func<bool> on,Action<bool> set)
    {
        return Stack(Check(title,on(),value=>{ set(value); Sync(); }).Id(id),
            Txt(detail,mono?11.5:12.5,"Muted",mono:mono).Space(2,left:26)).Space(0,8);
    }

    static Button WebLink(string title,string url)
    {
        var link=Btn(Txt(title,12.5,"Accent"),()=>{
            try { System.Diagnostics.Process.Start(new System.Diagnostics.ProcessStartInfo(url) {UseShellExecute=true})?.Dispose(); }
            catch (System.ComponentModel.Win32Exception) { MessageBox.Show(url); }
        },bare:true);
        link.ToolTip=url;
        return link;
    }

    void SyncAutofocus()
    {
        if(afWarning==null)return;
        afWarning.Visibility=State.AfMask!=0 ? Visibility.Visible : Visibility.Collapsed;
    }
}
