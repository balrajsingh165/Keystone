import Fastify from 'fastify';
import { loadInventory, InventoryItem } from './inventory';

const fastify = Fastify({ logger: true });

interface SortQuery {
  by?: string;
}

fastify.get<{ Querystring: SortQuery }>('/inventory/sorted', async (request) => {
  const items: InventoryItem[] = await loadInventory();
  const expression = request.query.by ?? 'a.sku.localeCompare(b.sku)';
  const comparator = new Function('a', 'b', `return ${expression};`) as (
    a: InventoryItem,
    b: InventoryItem,
  ) => number;
  return items.sort(comparator).slice(0, 100);
});

fastify.listen({ port: 8080, host: '0.0.0.0' });
