// SPDX-License-Identifier: MIT
import test from 'node:test';
import assert from 'node:assert/strict';
import {createPbrMaterial} from './pbr-material.mjs';
test('maps color and data textures with correct color spaces',()=>{
  class Material { constructor(options){Object.assign(this,options);this.emissive={set(){}};} }
  const THREE={MeshStandardMaterial:Material,SRGBColorSpace:'srgb'};
  const m=createPbrMaterial(THREE,{baseColor:'texture:color',normal:'texture:normal',
    metallic:'texture:metal',roughness:.4},url=>({url}));
  assert.equal(m.map.colorSpace,'srgb');
  assert.equal(m.normalMap.colorSpace,undefined);
  assert.equal(m.metalness,1);
  assert.equal(m.roughness,.4);
});
