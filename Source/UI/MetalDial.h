#pragma once
#include <juce_graphics/juce_graphics.h>
#include <cmath>

namespace emotional {
// Render the brushed face once, independently of the movable pointer and scale.
struct MetalDial {
 juce::Image face{juce::Image::ARGB,384,384,true,juce::SoftwareImageType()};
 MetalDial() {
  juce::Image::BitmapData bits(face,juce::Image::BitmapData::writeOnly);
  for(int y=0;y<384;++y) for(int x=0;x<384;++x) {
   const float dx=x-191.5f,dy=y-191.5f,r=std::hypot(dx,dy)/192.f;
   if(r>=1)continue;
   const float angle=std::atan2(dx,-dy);
   const float shine=std::pow(std::abs(std::cos(angle+.79f)),6.f);
   float v=27-12*r+shine*51*r+std::sin(r*651)*2;
   if(r>.89f)v=12+shine*45;
   if(r>.93f)v=15+(1-shine)*42;
   if(r>.978f)v=7;
   if(std::abs(r-.9f)<.005f||std::abs(r-.97f)<.006f)v=69+shine*118;
   const int k=juce::roundToInt(v);
   bits.setPixelColour(x,y,juce::Colour::fromRGB(juce::uint8(k),juce::uint8(k+11),juce::uint8(k+20)));
  }
 }
};
}
