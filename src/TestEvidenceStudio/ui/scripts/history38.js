/* Bounded, draft-local command history. No project, evidence or verdict snapshots. */
(function(g){'use strict';
class DraftHistory38 {
 constructor(initial,limit=50){this.initial=structuredClone(initial);this.value=structuredClone(initial);this.entries=[];this.cursor=0;this.limit=limit;}
 commit(next,label){const changes=[];for(const id of Object.keys(this.value)){const a=this.value[id],b=next[id];if(!b)throw Error('履歴の対象が変わりました');if(a.kind!==b.kind||a.reason!==b.reason)changes.push({id,before:{...a},after:{...b}})}if(!changes.length)return 0;
 this.entries.splice(this.cursor);this.entries.push({label,changes,time:new Date().toISOString()});if(this.entries.length>this.limit)this.entries.shift();this.cursor=this.entries.length;this.value=structuredClone(next);return changes.length;}
 undo(){if(!this.cursor)return null;const cmd=this.entries[--this.cursor];for(const c of cmd.changes)this.value[c.id]={...c.before};return cmd;}
 redo(){if(this.cursor===this.entries.length)return null;const cmd=this.entries[this.cursor++];for(const c of cmd.changes)this.value[c.id]={...c.after};return cmd;}
 get dirty(){return JSON.stringify(this.value)!==JSON.stringify(this.initial)}
}
g.DraftHistory38=DraftHistory38;
})(globalThis);
