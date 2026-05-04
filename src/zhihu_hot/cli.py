import asyncio
from typing import Optional

import typer

from .client import ZhihuApiError, ZhihuClient
from .output import format_console, format_csv, format_json
from .parser import parse_hot_list

app = typer.Typer(help="知乎热榜爬虫 - 获取知乎实时热门话题")


@app.command()
def fetch(
    limit: int = typer.Option(10, "--limit", "-n", help="获取条数 (1-50)"),
    output: Optional[str] = typer.Option(
        None, "--output", "-o", help="输出文件路径 (.json 或 .csv)"
    ),
    format: str = typer.Option(
        "table", "--format", "-f", help="输出格式: table, json, csv"
    ),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="显示详细信息"),
    cookie: Optional[str] = typer.Option(
        None, "--cookie", "-c", help="知乎 Cookie (Web API 备用)"
    ),
):
    """获取知乎热榜"""
    try:
        raw = asyncio.run(_fetch(limit, cookie, verbose))
        topics = parse_hot_list(raw)

        if not topics:
            typer.echo("未获取到热榜数据", err=True)
            raise typer.Exit(1)

        if output:
            fmt = format
            if fmt == "table":
                ext = output.rsplit(".", 1)[-1].lower()
                fmt = "json" if ext == "json" else "csv"

            if fmt == "json":
                format_json(topics, output)
            else:
                format_csv(topics, output)
            typer.echo(f"已保存到 {output}")
        else:
            if format in ("json", "csv"):
                typer.echo("请使用 --output 指定输出文件路径", err=True)
                raise typer.Exit(1)
            format_console(topics, limit)

    except ZhihuApiError as e:
        typer.echo(f"❌ {e}", err=True)
        raise typer.Exit(1)
    except KeyboardInterrupt:
        typer.echo("\n已取消")
        raise typer.Exit(0)


async def _fetch(limit: int, cookie: str | None, verbose: bool) -> dict:
    client = ZhihuClient(limit=limit)
    try:
        if verbose:
            typer.echo("正在获取知乎热榜...")
        return await client.fetch_hot_list()
    finally:
        await client.close()
