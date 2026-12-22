// SPDX-License-Identifier: MIT
// Translate explicitly declared Unreal PBR inputs to Three.js materials.
export function createPbrMaterial(THREE, inputs, loadTexture) {
  const material=new THREE.MeshStandardMaterial({
    color: typeof inputs.baseColor==='string' && !inputs.baseColor.startsWith('texture:') ? inputs.baseColor : 0xffffff,
    roughness: typeof inputs.roughness==='number' ? inputs.roughness : 1,
    metalness: typeof inputs.metallic==='number' ? inputs.metallic : 0
  });
  const channels={baseColor:'map',normal:'normalMap',roughness:'roughnessMap',
    metallic:'metalnessMap',occlusion:'aoMap',emissive:'emissiveMap'};
  for (const [channel,property] of Object.entries(channels)) {
    if (typeof inputs[channel]!=='string' || !inputs[channel].startsWith('texture:')) continue;
    const texture=loadTexture(inputs[channel].slice(8));
    if (channel==='baseColor' || channel==='emissive') texture.colorSpace=THREE.SRGBColorSpace;
    material[property]=texture;
  }
  if (material.metalnessMap) material.metalness=1;
  if (typeof inputs.emissive==='string' && !inputs.emissive.startsWith('texture:')) material.emissive.set(inputs.emissive);
  else if (material.emissiveMap) material.emissive.set(0xffffff);
  return material;
}
