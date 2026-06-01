import asyncio
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

async def pipe_streams(reader, writer, direction, callback=None):
    """Transmite datos de un lado a otro (Cliente <-> Destino)"""
    try:
        while True:
            data = await reader.read(4096)
            if not data:
                break
            if callback:
                callback(direction, data)
            writer.write(data)
            await writer.drain()
    except Exception as e:
        logging.debug(f"Conexión interceptada/cerrada en {direction}: {e}")
    finally:
        writer.close()

async def handle_client(client_reader, client_writer, target_host, target_port, callback):
    """Maneja la petición entrante y la conecta con el destino real"""
    try:
        target_reader, target_writer = await asyncio.open_connection(target_host, target_port)
    except Exception as e:
        logging.error(f"No se pudo conectar al destino {target_host}:{target_port} -> {e}")
        client_writer.close()
        return
    await asyncio.gather(
        pipe_streams(client_reader, target_writer, "REQ", callback),
        pipe_streams(target_reader, client_writer, "RES", callback)
    )

async def start_proxy(proxy_port, target_host, target_port, callback):
    """Arranca el servidor proxy en el puerto especificado"""
    server = await asyncio.start_server(
        lambda r, w: handle_client(r, w, target_host, target_port, callback),
        '0.0.0.0', proxy_port)
    logging.info(f"🛰️ Núcleo Proxy escuchando en el puerto {proxy_port} -> Redirigiendo a {target_host}:{target_port}")
    return server