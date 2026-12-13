// Search the unmodified scalar array, independently of the lookup table.
export function extremum(actors, field, direction, scope = '') {
  let best = null;
  const cell = field.association === 'cell';
  for (const [id, { actor, data }] of actors) {
    if ((scope && id !== scope) || !data || !actor.getVisibility() || actor.getProperty().getOpacity() <= 0) continue;
    const attributes = cell ? data.getCellData() : data.getPointData();
    const values = attributes.getArrayByName(field.name)?.getData();
    if (!values) continue;
    const faces = data.getPolys().getData();
    let cellId = 0;
    for (let offset = 0; offset < faces.length; cellId++) {
      const count = faces[offset++];
      for (let i = 0; i < (cell ? 1 : count); i++) {
        const pointId = cell ? null : faces[offset + i];
        const value = values[cell ? cellId : pointId];
        if (!Number.isFinite(value)) continue;
        if (best && (direction === 'max' ? value <= best.value : value >= best.value)) continue;
        best = { id, data, cellId, pointId, value, offset, count };
      }
      offset += count;
    }
  }
  if (!best) return null;
  const xyz = best.data.getPoints().getData();
  const faces = best.data.getPolys().getData();
  const position = [0, 0, 0];
  const n = cell ? best.count : 1;
  for (let i = 0; i < n; i++) {
    const point = cell ? faces[best.offset + i] : best.pointId;
    for (let j = 0; j < 3; j++) position[j] += xyz[3 * point + j] / n;
  }
  return { ...best, position };
}
