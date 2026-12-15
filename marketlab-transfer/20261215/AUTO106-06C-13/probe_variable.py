# AUTO106-06C-13 isolated parity diagnostic; no account, orders or state writes.
import asyncio
from binance.strategy.runtime import node, workflow
from binance.strategy.node.capabilities import kline_stream, usdm_futures_exchange_info

@node('std:fetch', step_key=lambda symbol,interval,market_type,seg:f'{symbol}:{seg}')
async def k_stream(symbol,interval,market_type,seg):
    return kline_stream(symbol=symbol,interval=interval,market_type=market_type)

@node('std:fetch', step_key=lambda base,seg:f'{base}:{seg}')
async def fetch_proof(base,seg):
    return usdm_futures_exchange_info(baseAsset=base,limit=20)

@workflow
async def execute_strategy():
    node_results={}
    origins={'BTCUSDT':(None,None,('BTC',None))}
    for symbol in origins:
        node_results['entry_sample']=await k_stream(symbol=symbol,interval='1m',market_type='futures',seg=2)
    for symbol in origins:
        origin=origins[symbol]
        base=origin[2][0]
        node_results['waiting_proof']=await fetch_proof(base=base,seg=4)
    return node_results

async def main():
    # One bounded diagnostic round if explicitly run. Audit only is requested.
    await execute_strategy()
