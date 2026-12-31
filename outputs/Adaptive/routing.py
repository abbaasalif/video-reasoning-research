"""Exploratory replay on saved model outputs. No labels enter routing."""
def route(first,second,abstain):
    return second if first==abstain else first
POLICIES={'retry_uniform':('direct','uniform'),'retry_adaptive':('direct','adaptive'),
          'wide_first':('uniform','adaptive'),'close_first':('adaptive','uniform')}
def replay(answer,abstain):
    return {name:route(answer[a],answer[b],abstain) for name,(a,b) in POLICIES.items()}
