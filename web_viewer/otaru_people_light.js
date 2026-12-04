// Match the changing light on a pedestrian to the same world-space field as the pavement.
const field = `
  uniform sampler2D illumination;
  uniform float nightLight, lampGain, blueGain;
  vec2 lightAt(vec2 xz){
    return texture2D(illumination,(xz+vec2(434.,820.))/vec2(1024.,2048.)).gb;
  }
  vec2 towardsLamp(vec2 xz){
    vec2 a=vec2(1.24,0.);
    return vec2(lightAt(xz+a.xy).x-lightAt(xz-a.xy).x,
                lightAt(xz+a.yx).x-lightAt(xz-a.yx).x);
  }
`;
export function lightVisitors(root, map, night, lamps, blue){
  const uniforms={illumination:{value:map}, nightLight:night, lampGain:lamps, blueGain:blue};
  const seen=new Set();
  root.traverse(obj=>{
    if(!obj.name.startsWith('Winter guest')&&obj.name!=='Winter passengers')return;
    const mat=obj.material;
    if(seen.has(mat))return;
    seen.add(mat);
    const contact=obj.name==='Winter guest shadow';
    mat.customProgramCacheKey=()=>contact?'canal-visitor-shadow':'canal-visitor-light';
    mat.onBeforeCompile=s=>{
      Object.assign(s.uniforms,uniforms);
      const vary=contact?'varying vec2 footprint;':'varying vec3 visitorWorld;';
      s.vertexShader=field+vary+'\n'+s.vertexShader.replace('#include <project_vertex>',`
        mat4 placement=modelMatrix;
        #ifdef USE_INSTANCING
          placement=placement*instanceMatrix;
        #endif
        vec4 world=placement*vec4(transformed,1.);
        ${contact?`
          vec2 center=placement[3].xz, grad=towardsLamp(center);
          vec2 dir=grad/max(.001,length(grad));
          float reach=nightLight*min(lampGain,1.)*smoothstep(.012,.20,length(grad));
          vec2 offset=world.xz-center;
          world.xz-=dir*reach*(.47-1.86*dot(offset,dir));
          footprint=position.xz;`:'visitorWorld=world.xyz;'}
        vec4 mvPosition=viewMatrix*world;
        gl_Position=projectionMatrix*mvPosition;
      `);
      s.fragmentShader=field+vary+'\n'+s.fragmentShader;
      if(contact){
        s.fragmentShader=s.fragmentShader.replace('#include <opaque_fragment>',
          'diffuseColor.a=(.25+.30*nightLight)*(1.-smoothstep(.22,.97,length(footprint)));\n#include <opaque_fragment>');
      }else{
        s.fragmentShader=s.fragmentShader.replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
          vec2 light=lightAt(visitorWorld.xz), grad=towardsLamp(visitorWorld.xz);
          vec3 dir=normalize(vec3(grad.x,.14,grad.y));
          vec3 worldNormal=inverseTransformDirection(normal,viewMatrix);
          float wrap=.31+.84*max(0.,dot(dir,worldNormal));
          vec3 direct=vec3(1.42,.89,.49)*light.x*lampGain*wrap;
          vec3 bounce=vec3(.077,.087,.12)+vec3(.05,.095,.51)*light.y*blueGain;
          totalEmissiveRadiance+=nightLight*diffuseColor.rgb*(direct+bounce);
        `);
      }
    };
    mat.needsUpdate=true;
  });
}
