"""Static, publication-ready charts; empty series display an explicit note."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from .analysis import counts, dimension_counts, timeline, annual_by_type, country_genre
from .data_cleaning import ROOT

RED="#D82538"
BLUE="#347D91"
sns.set_theme(style="whitegrid", palette=[RED, BLUE, "#E5A34E", "#9693AB"])

def save_figures(df, directory=ROOT/"reports/figures"):
    directory.mkdir(parents=True, exist_ok=True)
    files=[]
    def chart(name,title,draw,xlabel="",ylabel=""):
        fig,ax=plt.subplots(figsize=(10,5.5),layout="constrained")
        ax.set_title(title,loc="left",fontsize=17,fontweight="bold",pad=14)
        draw(ax)
        ax.set_xlabel(xlabel)
        ax.set_ylabel(ylabel)
        sns.despine(ax=ax)
        target=directory/f"{name}.png"
        fig.savefig(target,dpi=180,facecolor="white")
        plt.close(fig)
        files.append(target)
    def empty(ax):
        ax.text(.5,.5,"No known values",ha="center",va="center",transform=ax.transAxes)
    def bars(s,horizontal=True):
        def draw(ax):
            if s.empty: return empty(ax)
            if horizontal:
                ax.barh(s.index.astype(str),s.values,color=RED)
                ax.invert_yaxis()
            else:
                ax.bar(s.index.astype(str),s.values,color=RED)
                ax.tick_params(axis="x",rotation=45)
        return draw
    def line(s):
        return lambda ax: ax.plot(s.index.astype(int),s.values,marker="o",color=RED) if not s.empty else empty(ax)
    def hist(s):
        return lambda ax: sns.histplot(s.dropna().astype(float),ax=ax,color=RED) if s.notna().any() else empty(ax)
    def donut(ax):
        s=counts(df,"type")
        if s.empty: return empty(ax)
        ax.pie(s.values,labels=s.index,autopct="%1.1f%%",wedgeprops={"width":.44},colors=[RED,BLUE])
    def heat(ax):
        matrix=country_genre(df)
        if matrix.empty: return empty(ax)
        sns.heatmap(matrix,ax=ax,cmap="Reds",annot=True,fmt="d")
    def stacked(ax):
        s=annual_by_type(df)
        if s.empty: return empty(ax)
        s.plot.bar(stacked=True,ax=ax,color=[RED,BLUE][:len(s.columns)])
    chart("01_type","Movies and TV shows",donut)
    chart("02_annual","Annual catalogue additions",line(timeline(df)),"Addition year","Titles")
    chart("03_countries","Top 10 listed countries",bars(dimension_counts(df,"country").head(10)),"Titles")
    chart("04_genres","Top 10 listed genres",bars(dimension_counts(df,"listed_in").head(10)),"Titles")
    chart("05_ratings","Known content ratings",bars(counts(df,"rating")),"Titles")
    chart("06_duration","Movie duration",hist(df.movie_minutes),"Minutes","Titles")
    chart("07_seasons","TV show seasons",bars(counts(df,"tv_seasons").sort_index(),False),"Seasons","Titles")
    chart("08_month","Additions by calendar month",bars(timeline(df,"addition_month"),False),"Month (1–12)","Titles")
    chart("09_directors","Top 10 listed directors",bars(dimension_counts(df,"director").head(10)),"Titles")
    chart("10_cast","Top 10 listed cast members",bars(dimension_counts(df,"cast").head(10)),"Titles")
    chart("11_release","Release year distribution",hist(df.release_year),"Release year","Titles")
    chart("12_country_genre","Country × genre title counts",heat)
    chart("13_type_year","Catalogue additions by type",stacked,"Addition year","Titles")
    chart("14_year_gap","Release-to-addition year difference",hist(df.release_to_addition_years),"Year difference (approx.)","Titles")
    chart("15_missing","Missing values by attribute",lambda ax: sns.heatmap(df.isna().mean().to_frame("Missing share"),ax=ax,cmap="Reds",vmin=0,vmax=1,annot=True,fmt=".0%"))
    return files
