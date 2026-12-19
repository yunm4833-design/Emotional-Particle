#include "GranularVisualizer.h"
#include "../DSP/GranularProcessor.h"
#include <algorithm>
#include "PrismData.h"
#include <cmath>
namespace granular {
namespace {
// The offline camera crop spans x=160..1760 and y=140..780 in the 1920-wide scene.
// Resource order follows the processor parameter, not the order of the buttons.
juce::Image loadPlate(int mood) {
 struct Asset { const char* data; int bytes; };
 #define PLATE(name) Asset{PrismData::name##_png, PrismData::name##_pngSize}
 const Asset assets[]={PLATE(Melancholic),PLATE(Anxious),PLATE(Dreamy),PLATE(Calm),
                       PLATE(Nostalgic),PLATE(Hopeful),PLATE(Lonely),PLATE(Furious)};
 #undef PLATE
 const auto& asset=assets[mood];
 const auto source=juce::ImageFileFormat::loadFrom(asset.data,asset.bytes);
 if(!source.isValid())return {};
 juce::Image plate(juce::Image::ARGB,source.getWidth(),source.getHeight(),false,juce::SoftwareImageType());
 juce::Image::BitmapData src(source,juce::Image::BitmapData::readOnly);
 juce::Image::BitmapData dst(plate,juce::Image::BitmapData::writeOnly);
 for(int y=0;y<src.height;++y) {
  const float vertical=std::min(y/47.f,(src.height-1-y)/145.f);
  for(int x=0;x<src.width;++x) {
   const float edge=std::min(x,src.width-1-x)/85.f;
   const float f=std::min({1.f,vertical,edge});
   dst.setPixelColour(x,y,src.getPixelColour(x,y).withAlpha(f*f*(3.f-2.f*f)));
  }
 }
 return plate;
}

// Centre lines in the same coordinates as the Cycles filaments. Live scope
// displacement and pulse travel are layered on these curves in paint().
float filament(int m,float u) {
 const float t=u*2-1;
 const float e=std::pow(std::max(0.f,1.f-t*t),1.3f);
 float y=0;
 switch(m) {
 case 0: y=407+e*(102*std::cos(t*8+.4f)+32*std::sin(t*13)); break;
 case 1: {
  const float h=std::floor(t*45)/45;
  y=398+e*(91*std::sin(32*h)+57*std::cos(67*h)); break;
 }
 case 2: {
  const float d=(t-.56f)/.24f;
  y=365+81*t*t+e*(98*std::sin(9.6f*t-.45f)-68*std::sin(5.7f*t+.03f)+36*std::sin(12*t+.42f));
  return (375+208*std::tanh((y-375)/195)+57*std::exp(-d*d)-140)/640;
 }
 case 3: y=417+44*e*std::sin(5*t); break;
 case 4: y=410+e*(77*std::sin(11*t)+50*std::cos(7*t)); break;
 case 5: y=428+e*(76*std::sin(11*t+.9f)-104*std::abs(std::sin(t*6.2f))); break;
 case 6: y=426+e*126*std::sin(6*t); break;
 default:y=425+e*(94*std::sin(14*t)-98*std::pow(std::sin(24*t),6.f)); break;
 }
 return (388+207*std::tanh((y-388)/185)-140)/640;
}

float grainLight(const GrainEvent& event,float envelope) noexcept {
 if(!std::isfinite(event.sourceLevel)||event.sourceLevel<=0) return 0;
 // Compress the visual range so a soft bass layer still has visible nuclei.
 const float sourceGlow=1.f-std::exp(-13.f*event.sourceLevel);
 return sourceGlow*std::sqrt(std::clamp(event.wet,0.f,1.f)*std::clamp(envelope,0.f,1.f));
}

juce::Point<float> grainTarget(const GrainEvent& event,float width,float height) noexcept {
 return {width*(.5f+.35f*event.pan+.22f*(.5f-event.readOffset)),
         height*(.48f-.30f*event.pitch/24.f)};
}

juce::Image makeBloom() {
 juce::Image image(juce::Image::ARGB,64,64,true,juce::SoftwareImageType());
 juce::Image::BitmapData pixels(image,juce::Image::BitmapData::writeOnly);
 for(int y=0;y<64;++y)for(int x=0;x<64;++x) {
  const float radius=std::hypot(x-31.5f,y-31.5f)/31.5f;
  const float falloff=std::clamp(1.f-radius,0.f,1.f);
  pixels.setPixelColour(x,y,juce::Colours::white.withAlpha(falloff*falloff*falloff));
 }
 return image;
}

void drawBloom(juce::Graphics& g,const juce::Image& bloom,juce::Point<float> centre,
               float radius,juce::Colour colour) {
 g.setColour(colour);
 g.drawImage(bloom,juce::Rectangle<float>(radius*2,radius*2).withCentre(centre),
             juce::RectanglePlacement::stretchToFit,true);
}
}

void GrainVisualModel::ingest(VisualTelemetry& t) noexcept {
 GrainEvent e;
 for(int n=0;n<4096 && t.grains.pop(e);++n){
  clock=std::max(clock,e.sampleStamp);
  if(e.generation<generation)continue;
  if(e.generation!=generation){clear();generation=e.generation;}
  if(e.kind==GrainEventKind::Reset){clear();continue;}
  if(e.slot>=particles.size())continue;
  auto& p=particles[e.slot];
  if(e.id<p.metadata.id)continue;
  if(e.kind==GrainEventKind::End){if(e.id==p.metadata.id)p.active=false;continue;}
  if(e.id!=p.metadata.id)p.placed=false;
  p.metadata=e;p.active=true;
  const float light=grainLight(e,e.envelopeGain);
  if(light>p.pendingPeak){p.pendingPeak=light;p.peakEvent=e;}
 }
 clock=std::max(clock,t.audioClock.load(std::memory_order_acquire));
 for(auto& p:particles) {
  if(p.active && (clock<p.metadata.birthSample || clock-p.metadata.birthSample>=std::uint64_t(p.metadata.length)))p.active=false;
  const auto& flash=p.peakEvent;
  // Discard old flashes after a closed editor or a full telemetry queue.
  if(clock>flash.sampleStamp&&double(clock-flash.sampleStamp)>.09*flash.sampleRate)p.pendingPeak=0;
 }
}
float GrainVisualModel::phase(const Particle& p) const noexcept {
 if(clock<=p.metadata.birthSample)return 0;
 return std::clamp(float(clock-1-p.metadata.birthSample)/float(std::max(1,p.metadata.length-1)),0.f,1.f);
}
float GrainVisualModel::envelope(const Particle& p) const noexcept {
 return GranularProcessor::windowEnvelope(phase(p),p.metadata.windowMorph,p.metadata.windowEdge);
}
int GrainVisualModel::activeCount() const noexcept {int n=0;for(auto& p:particles)n+=p.active;return n;}
GranularVisualizer::GranularVisualizer(VisualTelemetry& t):telemetry(t),bloom(makeBloom()){
 setInterceptsMouseClicks(false,false);setOpaque(false);
 lastFrame=lastClockChange=juce::Time::getMillisecondCounterHiRes()*.001;
 for(int n=0;n<8;++n){motion[n].reset(60,.8);motion[n].setCurrentAndTargetValue(n==2?1.f:0.f);}
 juce::Random random(671928);
 for(auto& p:flow) {
  const float u=random.nextFloat();
  p={u,random.nextFloat()+random.nextFloat()+random.nextFloat()-1.5f,
     random.nextFloat()*6.2831853f,.55f+random.nextFloat()*1.5f,random.nextFloat(),
     std::pow(std::max(0.f,std::sin(juce::MathConstants<float>::pi*u)),.7f)};
 }
 startTimerHz(60);
}
GranularVisualizer::~GranularVisualizer(){stopTimer();}
void GranularVisualizer::setTheme(juce::Colour b,juce::Colour a,juce::Colour s,int m){
 background=b;accent=a;secondary=s;m=std::clamp(m,0,7);if(!firstTheme&&m==mood)return;
 mood=m;
 // All editors run on the message thread and share the decoded optical layers.
 if(!scenes->plates[m].isValid())scenes->plates[m]=loadPlate(m);
 for(int n=0;n<8;++n) {
  const float target=n==m?1.f:0.f;
  if(firstTheme)motion[n].setCurrentAndTargetValue(target);
  else motion[n].setTargetValue(target);
 }
 firstTheme=false;
}
void GranularVisualizer::refreshNow(){
 const double now=juce::Time::getMillisecondCounterHiRes()*.001;
 const float dt=float(std::clamp(now-lastFrame,0.001,0.05));lastFrame=now;time+=dt;
 model.ingest(telemetry);
 if(model.clock!=lastClock){lastClock=model.clock;lastClockChange=now;}
 const bool idle=now-lastClockChange>.20;
 if(idle)model.clear();
 ScopePoint point;
 int samples=0;
 for(;samples<2048&&telemetry.scope.pop(point);++samples)history[historyWrite++%history.size()]=point;
 if(samples>0||idle) {
  const int recent=std::min(samples,24);
  float energy=0,peak=0;
  for(int n=0;n<recent;++n) {
   const float level=history[(historyWrite-1-unsigned(n))%history.size()].rms;
   if(!std::isfinite(level))continue;
   const float bounded=std::clamp(level,0.f,4.f);
   energy+=bounded*bounded;
   peak=std::max(peak,bounded);
  }
  const float target=recent>0?std::sqrt(energy/float(recent)):0.f;
  // Compare the newest peak with the slower envelope to catch attacks between frames.
  const float onset=std::clamp((peak-slowRms*1.6f-.015f)*4.f,0.f,1.f);
  if(onset>.12f&&onset>impact+.06f)impactAge=0;
  impact=std::max(onset,impact*std::exp(-dt*10.f));
  rms+=(target-rms)*(1-std::exp(-dt*(target>rms?85.f:16.f)));
  slowRms+=(target-slowRms)*(1-std::exp(-dt*7.f));
 } else {
  impact*=std::exp(-dt*10.f);
 }
 impactAge+=dt;
 const int steps=std::max(1,juce::roundToInt(dt*60.f));
 for(auto& s:motion)s.skip(steps);
 constexpr float speeds[]={.52f,3.7f,.85f,.29f,.65f,1.1f,.26f,2.7f};
 for(int n=0;n<8;++n)phaseTime+=dt*speeds[n]*motion[n].getCurrentValue();
 const float anxious=motion[1].getCurrentValue(),calm=motion[3].getCurrentValue();
 constexpr float spring[]={14,114,20,10,18,24,8,100},drag[]={14,7,9,17,11,10,19,6};
 float stiffness=0,damping=0;for(int n=0;n<8;++n){const float weight=std::clamp(motion[n].getCurrentValue(),0.f,1.f);stiffness+=spring[n]*weight;damping+=drag[n]*weight;}
 const float width=float(getWidth()),height=float(getHeight());
 for(auto& p:model.particles){
  p.trailEnergy*=std::exp(-dt*24.f);
  if(p.pendingPeak>.006f) {
   const auto& hit=p.peakEvent;
   const auto position=grainTarget(hit,width,height);
   p.trailOrigin=position;
   p.trailEnd=position+juce::Point<float>(-18.f-hit.pan*20.f,hit.pitch*.27f);
   p.trailColour=juce::Colour(hit.colour);
   p.trailEnergy=p.pendingPeak;
  }
  p.pendingPeak=0;
  if(!p.active)continue;
  const auto& e=p.metadata;const float phase=model.phase(p);
  const auto target=grainTarget(e,width,height);
  const float x=target.x;
  const float y=target.y-10*calm*phase;
  const float jitter=anxious*4*std::sin(time*130+float(e.id%31));
  if(!p.placed){p.x=x;p.y=y;p.vx=p.vy=0;p.placed=true;}
  p.vx+=((x+jitter-p.x)*stiffness-p.vx*damping)*dt;
  p.vy+=((y+jitter*.7f-p.y)*stiffness-p.vy*damping)*dt;
  p.x+=p.vx*dt;p.y+=p.vy*dt;
 }
 repaint();
}
void GranularVisualizer::paint(juce::Graphics& g) {
 const double began=juce::Time::getMillisecondCounterHiRes();
 const float width=float(getWidth()),height=float(getHeight());
 if(width<=1||height<=1)return;

 const float level=effectEnabled?1.f-std::exp(-5.f*rms):0.f;
 const juce::Point<float> core{width*.5f,height*(225.f/640.f)};
 const float zoom=1.f+.032f*impact;
 const juce::Rectangle<float> bounds(core.x*(1-zoom),core.y*(1-zoom),width*zoom,height*zoom);
 // Composite back to front. Normalising each pass by accumulated opacity
 // preserves brightness even when automation interrupts a crossfade.
 float accumulated=0, orbit=0, tilt=0, density=0;
 constexpr float radii[]={168,148,194,220,211,166,149,210};
 constexpr float angles[]={.36f,-.56f,-.31f,.03f,.18f,-.46f,.59f,-.17f};
 constexpr float counts[]={.70f,.8f,1,.23f,.53f,.7f,.15f,1};
 const float opacity=effectEnabled?.48f+.52f*std::min(1.f,level*1.3f+impact):.23f;
 for(int i=0;i<8;++i) {
  const float w=motion[i].getCurrentValue();
  if(w<=.001f)continue;
  const float alpha=std::clamp(w*opacity,0.f,1.f);
  accumulated+=alpha;
  g.setOpacity(alpha/std::max(alpha,1.f-opacity+accumulated));
  g.drawImage(scenes->plates[i],bounds,juce::RectanglePlacement::stretchToFit);
  orbit+=w*radii[i]; tilt+=w*angles[i]; density+=w*counts[i];
 }
 g.setOpacity(1.f);
 const float energy=effectEnabled?std::min(1.f,.72f*level+impact):0.f;
 drawBloom(g,bloom,core,height*(.14f+.34f*energy),accent.withAlpha(.68f*energy));
 drawBloom(g,bloom,core,height*(.09f+.12f*energy),juce::Colours::white.withAlpha(.92f*energy));
 for(int n=0;n<5;++n) {
  const float a=phaseTime*(.8f+.18f*n)+n*2.4f;
  if(std::sin(a)<0&&std::abs(std::cos(a))<.58f)continue;
  const float r=orbit*width*zoom/1600;
  const auto pos=core+juce::Point<float>(r*std::cos(a),r*(.31f*std::sin(a)+tilt*std::cos(a)));
  drawBloom(g,bloom,pos,9+energy*14,secondary.withAlpha(.2f+.78f*energy));
  g.setColour(juce::Colours::white.withAlpha(.36f+.6f*energy));
  g.fillEllipse(juce::Rectangle<float>(4,4).withCentre(pos));
 }

 const float swell=level+.85f*impact;
 const float motionTime=phaseTime;
 const auto wavePoint=[&](float u,float y){return juce::Point<float>(width*(.035f+.93f*u),y);};
 const auto wavePulse=[&](float u) {
  const float distance=std::abs(u-.5f);
  const float front=impactAge*1.7f;
  return impact*std::max(0.f,1.f-std::abs(distance-front)*13.f);
 };

 constexpr int ribbonSamples=128;
 std::array<float,ribbonSamples> centres{}, amplitudes{};
 for(int n=0;n<ribbonSamples;++n) {
  const float u=float(n)/(ribbonSamples-1);
  const float edge=std::sin(juce::MathConstants<float>::pi*u);
  const auto& point=history[(historyWrite+unsigned(2*n))%history.size()];
  const float mean=std::isfinite(point.mean)?std::clamp(point.mean,-1.f,1.f):0.f;
  const float input=std::isfinite(point.rms)?std::clamp(point.rms,0.f,1.f):0.f;
  const float excursion=(std::isfinite(point.minimum)&&std::isfinite(point.maximum))
      ?std::clamp((point.maximum-point.minimum)*.5f,0.f,1.f):0.f;
  float baseline=0;
  for(int m=0;m<8;++m) {
   const float weight=motion[m].getCurrentValue();
   if(weight>.001f)baseline+=weight*filament(m,u);
  }
  const float wave=std::sin(u*12.8f-motionTime)*.038f*level;
  centres[n]=height*(baseline+edge*(wave+.11f*mean));
  amplitudes[n]=height*edge*(.012f*level+.13f*(.65f*input+.35f*excursion)+.09f*wavePulse(u));
 }

 // Two bands trace the recent audio amplitude beneath the point cloud.
 if(effectEnabled&&level+impact>.002f) {
  for(int band=0;band<2;++band) {
   const float spread=band==0?2.9f:1.f;
   juce::Path ribbon;
   ribbon.preallocateSpace(6*ribbonSamples+8);
   for(int n=0;n<ribbonSamples;++n) {
    const auto p=wavePoint(float(n)/(ribbonSamples-1),centres[n]-spread*amplitudes[n]);
    if(n==0)ribbon.startNewSubPath(p);else ribbon.lineTo(p);
   }
   for(int n=ribbonSamples-1;n>=0;--n)
    ribbon.lineTo(wavePoint(float(n)/(ribbonSamples-1),centres[n]+spread*amplitudes[n]));
   ribbon.closeSubPath();
   const float alpha=band==0?.11f:.22f;
   juce::ColourGradient glow(accent.withAlpha(level*alpha*.15f),0,height*.44f,
                             secondary.withAlpha(level*alpha*.15f),width,height*.44f,false);
   glow.addColour(.48,accent.interpolatedWith(secondary,.45f).withAlpha(
      std::clamp(alpha*(level+impact),0.f,1.f)));
   g.setGradientFill(glow);
   g.fillPath(ribbon);
  }
 }

 for(size_t n=0;n<flow.size()&&float(n)<flow.size()*density;++n) {
  const auto& mote=flow[n];
  const bool ribbon=n%3!=0;
  const float pulse=wavePulse(mote.u);
  const int index=std::clamp(int(mote.u*(ribbonSamples-1)),0,ribbonSamples-1);
  auto position=wavePoint(mote.u,centres[index]);
  position.x+=std::sin(motionTime+mote.seed)*(3.f*level+8.f*pulse);
  position.y+=mote.y*mote.edge*(.09f*height+swell*.19f*height)*(ribbon?.22f:.82f);
  position.y+=std::sin(mote.u*20-motionTime+mote.seed)*mote.depth*(4+8*impact);
  const float brightness=(.22f+.78f*mote.depth)*mote.edge*std::clamp(level+pulse,0.f,1.f);
  if(brightness<.018f)continue;
  const float size=(.65f+mote.radius*.55f)*(1.f+.8f*level+1.15f*pulse);
  const auto colour=accent.interpolatedWith(secondary,mote.depth>.64f?.85f:.16f);
  g.setColour(colour.interpolatedWith(juce::Colours::white,ribbon?.67f:.22f)
                  .withAlpha(std::clamp(brightness*(ribbon?1.2f:.68f),0.f,1.f)));
  const float glitch=motion[1].getCurrentValue(), rain=motion[0].getCurrentValue();
  const auto dot=juce::Rectangle<float>(size*(1+glitch*5),size*(1+rain*3)).withCentre(position);
  // Several hundred sub-pixel ellipses previously created a path per point.
  // Use raster-aligned specks here. Real voices keep their circular halos.
  g.fillRect(dot.toNearestInt());
 }

 visible=0;
 if(effectEnabled)for(const auto& particle:model.particles) {
  const float light=particle.active?grainLight(particle.metadata,model.envelope(particle)):0.f;
  if(particle.trailEnergy>.009f) {
   const auto colour=particle.trailColour.interpolatedWith(secondary,.28f);
   const float tail=particle.trailEnergy;
   g.setGradientFill(juce::ColourGradient(colour.withAlpha(tail*.57f),particle.trailOrigin,
                                        colour.withAlpha(0.f),particle.trailEnd,false));
   g.drawLine({particle.trailOrigin,particle.trailEnd},1.2f+tail*3.5f);
   if(light<.06f)
    drawBloom(g,bloom,particle.trailOrigin,11.f+tail*17.f,colour.withAlpha(tail*.7f));
  }
  if(light<.008f)continue;
  ++visible;
  const auto centre=juce::Point<float>(particle.x,particle.y);
  const auto colour=juce::Colour(particle.metadata.colour).interpolatedWith(secondary,.24f);
  const float radius=2.2f+6.4f*light+3.f*light*impact;
  drawBloom(g,bloom,centre,13.f+radius*4.2f,colour.withAlpha(.78f*light));
  g.setColour(colour.withAlpha(.32f*light));
  g.drawEllipse(juce::Rectangle<float>(radius*3.5f,radius*3.5f).withCentre(centre),1.1f);
  g.setColour(colour.brighter(.3f).withAlpha(light));
  g.fillEllipse(juce::Rectangle<float>(radius*1.8f,radius*1.8f).withCentre(centre));
  g.setColour(juce::Colours::white.withAlpha(std::min(1.f,light*1.6f)));
  g.fillEllipse(juce::Rectangle<float>(radius*.85f,radius*.85f).withCentre(centre));
 }
 lastPaintMs=juce::Time::getMillisecondCounterHiRes()-began;
}
}
