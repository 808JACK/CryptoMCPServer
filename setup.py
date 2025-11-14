from setuptools import setup, find_packages

setup(
    name="crypto-mcp-server",
    version="1.0.0",
    description="MCP server for cryptocurrency market data",
    author="Your Name",
    packages=find_packages(),
    install_requires=[
        "mcp>=0.9.0",
        "ccxt>=4.0.0",
        "requests>=2.31.0",
        "cachetools>=5.3.0",
        "python-dotenv>=1.0.0",
        "aiohttp>=3.9.0",
    ],
    python_requires=">=3.8",
)
