"""Section 8 of the constitution as code. Every example there is a test in test_agency.py."""
from statistics import median


def new_followers(new_people, visit, follow):
    return new_people * visit * follow


def people_needed(goal, visit, follow):
    return goal / (visit * follow)


def orders(seen, message, buy):
    return seen * message * buy


def max_ad_cost(price, cost):
    """Most we can pay for one order without losing. Paying exactly this earns nothing."""
    return price - cost


def app_payers(seen, opened, installed, first_result, paid):
    return seen * opened * installed * first_result * paid


def strength(views, others):
    """How many times the usual. `others` = the same account's last 20, same kind, same age, not paid."""
    base = median(others[-20:]) if others else 0
    return views / base if base else None


def speed(last_day, day_before):
    return last_day / day_before if day_before else None


def tired(views_old_to_new):
    """Under 0.5: people are probably bored of the shape. Leave out anything younger than 7 days."""
    whole = median(views_old_to_new) if views_old_to_new else 0
    return median(views_old_to_new[-10:]) / whole if whole else None


def opening(skip_rate):
    return 1 - skip_rate


def staying(avg_watch_s, length_s):
    return avg_watch_s / length_s if length_s else None


def sending(shares, viewers):
    return shares / viewers if viewers else None


def share_of_voice(ours, everyone):
    return ours / everyone if everyone else None


def min_weekly_ad_budget(cost_per_result):
    return cost_per_result * 50


def fair(result, tries, usual=1, weight=5):
    """Pulls a small lucky sample back toward the usual."""
    return (result * tries + usual * weight) / (tries + weight)


def priority(effect, confidence, effort):
    return effect * confidence / effort


def catch_trend(hours_to_make, hours_left):
    return hours_to_make < hours_left / 2
