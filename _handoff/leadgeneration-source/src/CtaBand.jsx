import React from 'react';
import {ArrowUpRight} from '@phosphor-icons/react';

export const CTA_NOTE='Созвон 40 минут, без обязательств. Отвечаю сам.';
// Блок призыва внутри страницы: один вид на весь сайт (scripts/offer_block.py рисует тот же).
export function CtaBand({title, tg='https://t.me/dani_gzv', card=false}) {
 return <aside className={card?'cta-band cta-band--card':'wrap cta-band'}><p className="cta-band-title">{title}</p><p className="cta-note">{CTA_NOTE}</p>
  <div className="cta-actions"><a className="button button-yellow" href="#contact">Обсудить задачу<ArrowUpRight size={16}/></a><a className="button button-outline" href={tg}>Написать в Telegram<ArrowUpRight size={16}/></a></div></aside>;
}
// Первые предложения лида — над кнопкой, остальное — под ней (на телефоне кнопка видна сразу).
export function splitLead(text, limit=170) {
 const parts=text.split(/(?<=[.!?])\s+/);let head=parts.shift();
 while(parts.length&&(head+' '+parts[0]).length<=limit)head+=' '+parts.shift();
 return [head, parts.join(' ')];
}
