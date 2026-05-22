from app.schemas import (
    DiagnosticDetail,
    DiagnosticInput,
    DiagnosticMetric,
    DiagnosticResult,
    ParameterAssessment,
    Recommendation,
)


RULES = {
    "voltage": {
        "label": "Напряжение питания",
        "unit": "В",
        "normal": (360, 420),
        "warning": (342, 438),
        "weight": 10,
        "low": "Пониженное напряжение может вызывать перегрев и снижение момента.",
        "high": "Повышенное напряжение ускоряет старение изоляции и нагрев обмоток.",
    },
    "current": {
        "label": "Ток нагрузки",
        "unit": "А",
        "normal": (0, 115),
        "warning": (0, 130),
        "weight": 11,
        "high": "Ток выше расчетного указывает на перегрузку или механическое сопротивление.",
    },
    "temperature_c": {
        "label": "Температура корпуса",
        "unit": "°C",
        "normal": (-40, 75),
        "warning": (-40, 90),
        "weight": 13,
        "high": "Перегрев корпуса повышает риск повреждения обмоток и подшипников.",
    },
    "vibration_mm_s": {
        "label": "Вибрация",
        "unit": "мм/с",
        "normal": (0, 4.5),
        "warning": (0, 7.1),
        "weight": 14,
        "high": "Повышенная вибрация часто связана с дисбалансом, расцентровкой или износом опор.",
    },
    "insulation_mohm": {
        "label": "Сопротивление изоляции",
        "unit": "МОм",
        "normal": (10, 10000),
        "warning": (1, 10000),
        "weight": 16,
        "low": "Низкое сопротивление изоляции повышает вероятность пробоя и аварийного отказа.",
    },
    "bearing_temp_c": {
        "label": "Температура подшипников",
        "unit": "°C",
        "normal": (-40, 70),
        "warning": (-40, 85),
        "weight": 12,
        "high": "Рост температуры подшипников указывает на трение, недостаток смазки или износ.",
    },
    "noise_db": {
        "label": "Уровень шума",
        "unit": "дБ",
        "normal": (0, 80),
        "warning": (0, 92),
        "weight": 7,
        "high": "Шум выше нормы может быть признаком дефекта подшипников или вентилятора.",
    },
    "load_percent": {
        "label": "Загрузка",
        "unit": "%",
        "normal": (35, 100),
        "warning": (20, 115),
        "weight": 9,
        "low": "Слишком низкая загрузка снижает энергетическую эффективность режима.",
        "high": "Перегрузка сокращает ресурс и повышает тепловую нагрузку.",
    },
    "speed_rpm": {
        "label": "Частота вращения",
        "unit": "об/мин",
        "normal": (1350, 3150),
        "warning": (1200, 3600),
        "weight": 8,
        "low": "Пониженная скорость может указывать на просадку питания или перегрузку.",
        "high": "Повышенная скорость требует проверки привода и режима управления.",
    },
}

PARAMETER_CONTEXT = {
    "voltage": {
        "causes": [
            "нестабильность питающей сети",
            "перекос фаз или плохой контакт в клеммной коробке",
            "несоответствие режима питания паспортным данным",
        ],
        "actions": [
            "измерить линейные и фазные напряжения под нагрузкой",
            "проверить затяжку клемм и состояние кабельной линии",
            "сравнить питание с паспортным диапазоном машины",
        ],
    },
    "current": {
        "causes": [
            "перегрузка приводимого механизма",
            "межвитковый дефект или ухудшение изоляции",
            "повышенное механическое сопротивление в приводе",
        ],
        "actions": [
            "сравнить ток с паспортным номиналом и фактической загрузкой",
            "проверить приводимый механизм на заклинивание и трение",
            "измерить токи по фазам и оценить перекос",
        ],
    },
    "temperature_c": {
        "causes": [
            "недостаточное охлаждение корпуса",
            "засорение вентиляционных каналов",
            "работа при повышенной нагрузке",
        ],
        "actions": [
            "очистить вентиляционные каналы и проверить вентилятор",
            "измерить температуру повторно после стабилизации режима",
            "проверить ток нагрузки и условия окружающей среды",
        ],
    },
    "vibration_mm_s": {
        "causes": [
            "дисбаланс ротора",
            "расцентровка муфты или привода",
            "износ подшипниковых узлов",
        ],
        "actions": [
            "провести вибродиагностику по опорным точкам",
            "проверить центровку и крепление основания",
            "оценить состояние подшипников и ротора",
        ],
    },
    "insulation_mohm": {
        "causes": [
            "увлажнение или загрязнение обмоток",
            "старение изоляционного материала",
            "локальное повреждение изоляции",
        ],
        "actions": [
            "провести контроль мегомметром по регламенту",
            "очистить и просушить обмотки при необходимости",
            "сравнить результат с предыдущими измерениями",
        ],
    },
    "bearing_temp_c": {
        "causes": [
            "недостаток или деградация смазки",
            "износ тел качения или дорожек",
            "повышенная радиальная или осевая нагрузка",
        ],
        "actions": [
            "проверить смазку и состояние подшипникового узла",
            "измерить температуру на обеих опорах",
            "сопоставить нагрев с уровнем вибрации и шума",
        ],
    },
    "noise_db": {
        "causes": [
            "дефект подшипника",
            "задевание вентилятора или кожуха",
            "аэродинамический шум при загрязнении каналов",
        ],
        "actions": [
            "локализовать источник шума",
            "проверить вентилятор, кожух и крепеж",
            "сопоставить шум с вибрационным состоянием",
        ],
    },
    "load_percent": {
        "causes": [
            "изменение технологической нагрузки",
            "неверный подбор машины к механизму",
            "нарушение режима управления приводом",
        ],
        "actions": [
            "сверить фактическую загрузку с технологическим режимом",
            "проверить настройки привода и защиты",
            "оценить энергетическую эффективность режима",
        ],
    },
    "speed_rpm": {
        "causes": [
            "просадка питания или перегрузка",
            "ошибка настройки частотного привода",
            "проскальзывание или неисправность передачи",
        ],
        "actions": [
            "проверить скорость независимым тахометром",
            "сверить настройки привода и сигнал задания",
            "сравнить скорость с нагрузкой и током",
        ],
    },
}


def _assess_value(key: str, value: float) -> ParameterAssessment:
    rule = RULES[key]
    normal_min, normal_max = rule["normal"]
    warning_min, warning_max = rule["warning"]
    weight = rule["weight"]
    context = PARAMETER_CONTEXT[key]

    if normal_min <= value <= normal_max:
        return ParameterAssessment(
            key=key,
            label=rule["label"],
            value=value,
            unit=rule["unit"],
            status="normal",
            message="Параметр находится в рабочем диапазоне.",
            contribution=0,
            normal_range=_format_range(rule["normal"], rule["unit"]),
            warning_range=_format_range(rule["warning"], rule["unit"]),
            deviation="Отклонение не выявлено.",
            severity_points=0,
            possible_causes=[],
            control_actions=["продолжить периодический контроль параметра"],
        )

    if warning_min <= value <= warning_max:
        direction = "low" if value < normal_min else "high"
        message = rule.get(direction, "Параметр отклоняется от оптимального режима.")
        return ParameterAssessment(
            key=key,
            label=rule["label"],
            value=value,
            unit=rule["unit"],
            status="warning",
            message=message,
            contribution=round(weight * 0.55, 1),
            normal_range=_format_range(rule["normal"], rule["unit"]),
            warning_range=_format_range(rule["warning"], rule["unit"]),
            deviation=_deviation_text(value, rule["normal"], rule["unit"]),
            severity_points=round(weight * 0.55, 1),
            possible_causes=context["causes"],
            control_actions=context["actions"],
        )

    direction = "low" if value < warning_min else "high"
    message = rule.get(direction, "Параметр находится в аварийной зоне.")
    return ParameterAssessment(
        key=key,
        label=rule["label"],
        value=value,
        unit=rule["unit"],
        status="critical",
        message=message,
        contribution=weight,
        normal_range=_format_range(rule["normal"], rule["unit"]),
        warning_range=_format_range(rule["warning"], rule["unit"]),
        deviation=_deviation_text(value, rule["warning"], rule["unit"]),
        severity_points=weight,
        possible_causes=context["causes"],
        control_actions=context["actions"],
    )


def run_diagnostics(payload: DiagnosticInput) -> DiagnosticResult:
    values = payload.model_dump()
    assessments = [_assess_value(key, float(values[key])) for key in RULES]

    risk_points = sum(item.contribution for item in assessments)
    utilization_penalty = 0
    if payload.operating_hours > 40000:
        utilization_penalty = 5
    if payload.operating_hours > 80000:
        utilization_penalty = 9

    power_factor_hint = payload.power_kw * 1000 / max(payload.voltage * payload.current, 1)
    if power_factor_hint > 1.2 or power_factor_hint < 0.45:
        utilization_penalty += 4

    score = max(0, min(100, 100 - risk_points - utilization_penalty))
    critical_count = sum(1 for item in assessments if item.status == "critical")
    warning_count = sum(1 for item in assessments if item.status == "warning")

    if critical_count >= 2 or score < 55:
        status = "Критическое состояние"
        risk_level = "Высокий риск отказа"
        conclusion = "Эксплуатацию рекомендуется ограничить до устранения критических отклонений."
    elif critical_count == 1 or warning_count >= 3 or score < 75:
        status = "Требуется обслуживание"
        risk_level = "Средний риск"
        conclusion = "Машина работоспособна, но требует планового обслуживания и повторного контроля."
    else:
        status = "Исправное состояние"
        risk_level = "Низкий риск"
        conclusion = "Рабочие параметры соответствуют нормальному техническому состоянию."

    recommendations = _build_recommendations(payload, assessments, score)
    summary = _build_summary(payload, assessments, score, power_factor_hint)
    diagnostic_details = _build_diagnostic_details(payload, assessments, power_factor_hint)
    critical_factors = [f"{item.label}: {item.message}" for item in assessments if item.status == "critical"]

    return DiagnosticResult(
        score=round(score, 1),
        status=status,
        risk_level=risk_level,
        conclusion=conclusion,
        assessments=assessments,
        recommendations=recommendations,
        summary=summary,
        diagnostic_details=diagnostic_details,
        critical_factors=critical_factors,
        maintenance_plan=_build_maintenance_plan(assessments, critical_count, warning_count),
        monitoring_plan=_build_monitoring_plan(status, assessments),
        methodology=(
            "Диагностика выполняется по совокупной оценке электрических, тепловых и механических "
            "параметров. Каждый параметр сравнивается с нормальным и предупредительным диапазоном, "
            "после чего формируется штраф риска с учетом веса параметра, наработки и согласованности "
            "мощности, напряжения и тока."
        ),
    )


def _format_range(bounds: tuple[float, float], unit: str) -> str:
    low, high = bounds
    return f"{low:g}...{high:g} {unit}"


def _deviation_text(value: float, bounds: tuple[float, float], unit: str) -> str:
    low, high = bounds
    if value < low:
        return f"Ниже нижней границы на {low - value:g} {unit}."
    if value > high:
        return f"Выше верхней границы на {value - high:g} {unit}."
    return "В пределах допустимого диапазона."


def _build_summary(
    payload: DiagnosticInput,
    assessments: list[ParameterAssessment],
    score: float,
    power_factor_hint: float,
) -> list[DiagnosticMetric]:
    critical_count = sum(1 for item in assessments if item.status == "critical")
    warning_count = sum(1 for item in assessments if item.status == "warning")
    normal_count = sum(1 for item in assessments if item.status == "normal")
    risk_points = sum(item.contribution for item in assessments)

    return [
        DiagnosticMetric(
            label="Индекс технического состояния",
            value=f"{round(score, 1):g}",
            unit="баллов",
            interpretation="Чем выше значение, тем меньше совокупный риск отказа.",
        ),
        DiagnosticMetric(
            label="Отклонения параметров",
            value=f"{warning_count + critical_count}",
            unit="шт.",
            interpretation=f"Норма: {normal_count}, предупреждения: {warning_count}, критические: {critical_count}.",
        ),
        DiagnosticMetric(
            label="Суммарный штраф риска",
            value=f"{round(risk_points, 1):g}",
            unit="баллов",
            interpretation="Формируется из весов параметров, вышедших из рабочего диапазона.",
        ),
        DiagnosticMetric(
            label="Расчетный коэффициент мощности",
            value=f"{power_factor_hint:.2f}",
            interpretation="Оценочный показатель согласованности мощности, напряжения и тока.",
        ),
        DiagnosticMetric(
            label="Наработка",
            value=f"{payload.operating_hours:g}",
            unit="ч",
            interpretation=_operating_hours_text(payload.operating_hours),
        ),
    ]


def _build_diagnostic_details(
    payload: DiagnosticInput,
    assessments: list[ParameterAssessment],
    power_factor_hint: float,
) -> list[DiagnosticDetail]:
    details: list[DiagnosticDetail] = []
    critical = [item for item in assessments if item.status == "critical"]
    warnings = [item for item in assessments if item.status == "warning"]

    if critical:
        details.append(
            DiagnosticDetail(
                title="Критические отклонения",
                description=(
                    "Обнаружены параметры в аварийной зоне: "
                    + ", ".join(item.label.lower() for item in critical)
                    + ". Требуется приоритетная проверка до продолжения длительной эксплуатации."
                ),
                severity="critical",
            )
        )
    elif warnings:
        details.append(
            DiagnosticDetail(
                title="Предупредительные отклонения",
                description=(
                    "Есть признаки ухудшения режима: "
                    + ", ".join(item.label.lower() for item in warnings)
                    + ". Рекомендуется плановое обслуживание и повторный контроль."
                ),
                severity="warning",
            )
        )
    else:
        details.append(
            DiagnosticDetail(
                title="Стабильный режим",
                description="Все контролируемые параметры находятся в нормальных рабочих диапазонах.",
                severity="info",
            )
        )

    thermal = _find_assessment(assessments, "temperature_c")
    bearing = _find_assessment(assessments, "bearing_temp_c")
    vibration = _find_assessment(assessments, "vibration_mm_s")
    insulation = _find_assessment(assessments, "insulation_mohm")

    if thermal.status != "normal" or bearing.status != "normal":
        details.append(
            DiagnosticDetail(
                title="Тепловое состояние",
                description=(
                    "Повышенный нагрев требует проверки охлаждения, вентиляции, смазки и фактической нагрузки. "
                    "Тепловой режим напрямую влияет на ресурс изоляции и подшипников."
                ),
                severity="critical" if thermal.status == "critical" or bearing.status == "critical" else "warning",
            )
        )

    if vibration.status != "normal":
        details.append(
            DiagnosticDetail(
                title="Механическое состояние",
                description=(
                    "Вибрационное отклонение может указывать на дисбаланс, расцентровку, ослабление крепежа "
                    "или развитие дефекта подшипников."
                ),
                severity="critical" if vibration.status == "critical" else "warning",
            )
        )

    if insulation.status != "normal":
        details.append(
            DiagnosticDetail(
                title="Изоляционная система",
                description=(
                    "Снижение сопротивления изоляции является одним из наиболее опасных признаков, "
                    "так как повышает вероятность пробоя и аварийного отключения."
                ),
                severity="critical" if insulation.status == "critical" else "warning",
            )
        )

    if power_factor_hint > 1.2 or power_factor_hint < 0.45:
        details.append(
            DiagnosticDetail(
                title="Согласованность электрических измерений",
                description=(
                    "Мощность, ток и напряжение выглядят несогласованно. Стоит проверить единицы измерения, "
                    "схему включения измерителей и коэффициент мощности."
                ),
                severity="warning",
            )
        )

    if payload.operating_hours > 80000:
        details.append(
            DiagnosticDetail(
                title="Высокая наработка",
                description="Наработка превышает 80 000 часов, поэтому нужен расширенный контроль ресурса узлов.",
                severity="warning",
            )
        )

    return details


def _build_maintenance_plan(
    assessments: list[ParameterAssessment],
    critical_count: int,
    warning_count: int,
) -> list[str]:
    if critical_count:
        interval = "выполнить внеплановую проверку до продолжения длительной эксплуатации"
    elif warning_count:
        interval = "запланировать обслуживание в ближайший регламентный интервал"
    else:
        interval = "оставить плановое обслуживание по действующему регламенту"

    tasks = [interval]
    for item in assessments:
        if item.status != "normal":
            tasks.extend(item.control_actions[:2])

    return _unique(tasks)[:8]


def _build_monitoring_plan(status: str, assessments: list[ParameterAssessment]) -> list[str]:
    problematic = [item for item in assessments if item.status != "normal"]
    if not problematic:
        return [
            "повторять контроль рабочих параметров по сменному или плановому графику",
            "фиксировать тренд температуры, вибрации и сопротивления изоляции",
            "сравнивать новые измерения с текущим отчетом как базовой точкой",
        ]

    period = "ежесменно" if "Критическое" in status else "еженедельно"
    plan = [f"контролировать отклоненные параметры {period} до стабилизации режима"]
    plan.extend(f"отслеживать параметр: {item.label.lower()}" for item in problematic)
    plan.append("после корректирующих действий выполнить повторную диагностику")
    return _unique(plan)[:7]


def _operating_hours_text(hours: float) -> str:
    if hours > 80000:
        return "Высокая наработка, требуется расширенная оценка остаточного ресурса."
    if hours > 40000:
        return "Повышенная наработка, желательно усилить контроль узлов износа."
    return "Наработка не создает дополнительного штрафа риска."


def _find_assessment(assessments: list[ParameterAssessment], key: str) -> ParameterAssessment:
    return next(item for item in assessments if item.key == key)


def _unique(items: list[str]) -> list[str]:
    result: list[str] = []
    seen = set()
    for item in items:
        if item not in seen:
            result.append(item)
            seen.add(item)
    return result


def _build_recommendations(
    payload: DiagnosticInput,
    assessments: list[ParameterAssessment],
    score: float,
) -> list[Recommendation]:
    recommendations: list[Recommendation] = []
    problematic = [item for item in assessments if item.status != "normal"]

    for item in problematic:
        if item.key == "insulation_mohm":
            recommendations.append(
                Recommendation(priority="high", text="Провести измерение изоляции мегомметром, очистку и сушку обмоток.")
            )
        elif item.key in {"temperature_c", "bearing_temp_c"}:
            recommendations.append(
                Recommendation(priority="high", text="Проверить охлаждение, вентиляционные каналы, смазку и состояние подшипников.")
            )
        elif item.key == "vibration_mm_s":
            recommendations.append(
                Recommendation(priority="high", text="Выполнить вибродиагностику, балансировку ротора и проверку центровки.")
            )
        elif item.key in {"current", "load_percent"}:
            recommendations.append(
                Recommendation(priority="medium", text="Сверить фактическую нагрузку с паспортной и проверить приводимый механизм.")
            )
        elif item.key == "voltage":
            recommendations.append(
                Recommendation(priority="medium", text="Проверить качество питающей сети, клеммные соединения и перекос фаз.")
            )
        else:
            recommendations.append(
                Recommendation(priority="low", text=f"Провести дополнительный контроль параметра: {item.label.lower()}.")
            )

    if payload.operating_hours > 40000:
        recommendations.append(
            Recommendation(priority="medium", text="Учитывая наработку, запланировать расширенное техническое обслуживание.")
        )

    if score >= 85 and not problematic:
        recommendations.append(
            Recommendation(priority="low", text="Продолжить эксплуатацию с периодическим контролем рабочих параметров.")
        )

    seen = set()
    unique: list[Recommendation] = []
    for item in recommendations:
        if item.text not in seen:
            unique.append(item)
            seen.add(item.text)
    return unique[:6]
