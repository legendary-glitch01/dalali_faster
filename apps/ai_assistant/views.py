import uuid
import google.genai as genai
from django.conf import settings
from django.http import JsonResponse
from django.shortcuts import render, get_object_or_404
from django.views import View
from django.contrib.auth.mixins import LoginRequiredMixin
from django.utils.translation import gettext_lazy as _
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator

from apps.listings.models import Listing
from .models import AIConversation, AIMessage, AIGeneratedListing, AIPriceEstimate


@method_decorator(csrf_exempt, name='dispatch')
class AIChatView(View):
    """Real-time AI chatbot for real estate questions"""

    def get(self, request):
        return render(request, 'ai_assistant/chat.html')

    def post(self, request):
        message = request.POST.get('message') or ''
        conversation_type = request.POST.get('type', 'general')

        if not request.session.session_key:
            request.session.save()

        session_id = request.POST.get('session_id') or request.session.session_key or str(uuid.uuid4())

        conversation, _created = AIConversation.objects.get_or_create(
            session_id=session_id,
            defaults={
                'user': request.user if request.user.is_authenticated else None,
                'conversation_type': conversation_type,
            },
        )

        if not message.strip():
            return JsonResponse({'response': 'Please provide a question.', 'session_id': session_id}, status=400)

        fallback_response = (
            'I can help with Tanzanian property guidance, pricing, and the next steps for a safe deal. '
            'Try asking about pricing, paperwork, or an area like Dar es Salaam or Arusha.'
        )

        try:
            if not getattr(settings, 'GEMINI_API_KEY', None):
                raise RuntimeError('Gemini API key is not configured')

            client = genai.Client(api_key=settings.GEMINI_API_KEY)
            system_prompt = """
            Wewe ni mtaalamu wa mali isiyokithiri nchini Tanzania.
            Unajua sheria za ardhi, kodi, michakato ya kununua/kukodisha,
            na soko la mali Tanzania. Jibu kwa Kiswahili au Kiingereza kulingana na lugha ya mtumiaji.

            Mada unazoweza kujibu:
            1. Mikataba ya upangaji (tenancy agreements)
            2. Kodi ya mali (property tax, capital gains tax)
            3. Mchakato wa kununua kiwanja
            4. Sheria za ardhi nchini Tanzania
            5. Bei za mali katika maeneo mbalimbali
            6. Ushauri wa uwekezaji wa mali
            """

            recent = list(conversation.messages.order_by('-created_at')[:10])[::-1]
            history = [
                {'role': 'model' if msg.role == 'assistant' else 'user', 'parts': [{'text': msg.content}]}
                for msg in recent if msg.role in ('user', 'assistant')
            ]

            chat = client.chats.create(
                model=settings.GEMINI_MODEL,
                config={'system_instruction': system_prompt},
                history=history,
            )
            response = chat.send_message(message)

            def extract_content_text(genai_response):
                candidates = getattr(genai_response, 'candidates', None)
                if candidates:
                    first = candidates[0]
                    content = getattr(first, 'content', None)
                    if content and getattr(content, 'parts', None):
                        return ''.join(
                            part.text or ''
                            for part in content.parts
                            if getattr(part, 'text', None)
                        ).strip()
                parsed = getattr(genai_response, 'parsed', None)
                if isinstance(parsed, str):
                    return parsed
                if hasattr(parsed, 'text'):
                    return parsed.text
                return ''

            assistant_text = extract_content_text(response) or fallback_response

            AIMessage.objects.create(conversation=conversation, role='user', content=message)
            ai_msg = AIMessage.objects.create(
                conversation=conversation,
                role='assistant',
                content=assistant_text,
                model_used=settings.GEMINI_MODEL,
            )

            return JsonResponse({
                'response': assistant_text,
                'session_id': session_id,
                'message_id': str(ai_msg.id),
            })

        except Exception as e:
            AIMessage.objects.create(conversation=conversation, role='user', content=message)
            AIMessage.objects.create(conversation=conversation, role='assistant', content=fallback_response)
            return JsonResponse({
                'response': fallback_response,
                'session_id': session_id,
                'message': _('Samahani, kuna tatizo la muda. Tafadhali jaribu tena baadaye.'),
            })


class GenerateListingView(LoginRequiredMixin, View):
    """AI Listing Generator - Dalali inputs keywords, AI writes description"""
    
    def post(self, request):
        keywords = request.POST.get('keywords', '')
        language = request.POST.get('language', 'sw')
        
        client = genai.Client(api_key=settings.GEMINI_API_KEY)
        
        lang_instruction = "Kiswahili" if language == 'sw' else "English"
        
        prompt = f"""
        Create a compelling real estate listing from these keywords: "{keywords}"
        
        Generate in {lang_instruction}:
        1. A catchy title (max 80 chars)
        2. A persuasive description (200-300 words) with HTML formatting
        3. Suggested price range in TZS
        4. Key features to highlight (as bullet points)
        5. Suggested location if mentioned in keywords
        
        Format as JSON:
        {{
            "title": "...",
            "description": "...",
            "price_min": 0,
            "price_max": 0,
            "features": ["...", "..."],
            "location": "..."
        }}
        
        Make it professional, trustworthy, and appealing to Tanzanian buyers.
        Use persuasive language that builds trust.
        """
        
        try:
            response = client.models.generate_content(
                model=settings.GEMINI_MODEL,
                contents=prompt
            )
            
            def extract_content_text(genai_response):
                candidates = getattr(genai_response, 'candidates', None)
                if candidates:
                    first = candidates[0]
                    content = getattr(first, 'content', None)
                    if content and getattr(content, 'parts', None):
                        return ''.join(
                            part.text or ''
                            for part in content.parts
                            if getattr(part, 'text', None)
                        ).strip()
                parsed = getattr(genai_response, 'parsed', None)
                if isinstance(parsed, str):
                    return parsed
                if hasattr(parsed, 'text'):
                    return parsed.text
                return ''

            # Parse response (handle JSON or text)
            import json
            import re
            
            text = extract_content_text(response)
            if not text:
                text = ''
            # Try to extract JSON
            json_match = re.search(r'\{.*\}', text, re.DOTALL)
            
            if json_match:
                data = json.loads(json_match.group())
            else:
                # Fallback: create from text
                data = {
                    'title': keywords[:80],
                    'description': text,
                    'price_min': 0,
                    'price_max': 0,
                    'features': [],
                    'location': ''
                }
            
            # Save generated listing
            generated = AIGeneratedListing.objects.create(
                dalali=request.user,
                input_keywords=keywords,
                input_language=language,
                generated_title=data.get('title', '')[:200],
                generated_description=data.get('description', ''),
                suggested_price_min=data.get('price_min'),
                suggested_price_max=data.get('price_max'),
                suggested_location=data.get('location', ''),
                suggested_features=data.get('features', [])
            )
            
            return JsonResponse({
                'success': True,
                'title': generated.generated_title,
                'description': generated.generated_description,
                'price_min': generated.suggested_price_min,
                'price_max': generated.suggested_price_max,
                'features': generated.suggested_features,
                'location': generated.suggested_location,
                'id': str(generated.id)
            })
        
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': str(e)
            }, status=500)


class PriceEstimateView(View):
    """Automated Valuation Model (AVM)"""
    
    def post(self, request):
        listing_id = request.POST.get('listing_id')
        listing = get_object_or_404(Listing, id=listing_id)
        
        # Get comparable listings
        comparables = Listing.objects.filter(
            listing_type=listing.listing_type,
            region=listing.region,
            status__in=['available', 'sold', 'rented']
        ).exclude(id=listing.id)[:20]
        
        if not comparables:
            return JsonResponse({
                'estimate': None,
                'message': _('Hakuna data ya kulinganisha kwa sasa.')
            })
        
        # Calculate statistics
        prices = [c.price for c in comparables if c.price > 0]
        avg_price = sum(prices) / len(prices) if prices else 0
        
        # Adjust based on features
        adjustment = 1.0
        
        if hasattr(listing, 'accommodation_details') and listing.accommodation_details:
            if listing.accommodation_details.has_independent_electricity:
                adjustment += 0.05
            if listing.accommodation_details.has_dawasa_water:
                adjustment += 0.03
            if listing.accommodation_details.is_fenced:
                adjustment += 0.02
        
        estimated = avg_price * adjustment
        
        # Save estimate
        estimate = AIPriceEstimate.objects.create(
            listing=listing,
            comparable_listings=[str(c.id) for c in comparables],
            comparable_count=len(comparables),
            estimated_price=estimated,
            price_range_low=estimated * 0.8,
            price_range_high=estimated * 1.2,
            confidence_score=min(len(comparables) * 5, 95),
            average_price_in_area=avg_price
        )
        
        # Update listing
        listing.ai_price_estimate = estimated
        listing.ai_price_confidence = estimate.confidence_score
        listing.save(update_fields=['ai_price_estimate', 'ai_price_confidence'])
        
        return JsonResponse({
            'estimate': estimated,
            'range_low': estimate.price_range_low,
            'range_high': estimate.price_range_high,
            'confidence': estimate.confidence_score,
            'comparables': len(comparables),
            'market_trend': 'rising' if estimated > avg_price else 'stable'
        })