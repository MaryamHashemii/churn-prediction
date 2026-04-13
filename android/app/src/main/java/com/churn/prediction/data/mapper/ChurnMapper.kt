package com.churn.prediction.data.mapper

import com.churn.prediction.data.remote.dto.ChurnRequestDto
import com.churn.prediction.data.remote.dto.ChurnResponseDto
import com.churn.prediction.domain.model.ChurnPrediction
import com.churn.prediction.domain.model.CustomerData

fun CustomerData.toDto(): ChurnRequestDto = ChurnRequestDto(
    tenure = tenure,
    monthlyCharges = monthlyCharges,
    totalCharges = totalCharges,
    contract = contract?.apiValue,
    internetService = internetService?.apiValue,
    paymentMethod = paymentMethod?.apiValue,
    gender = gender,
    seniorCitizen = seniorCitizen?.let { if (it) 1 else 0 },
    partner = partner?.let { if (it) "Yes" else "No" },
    dependents = dependents?.let { if (it) "Yes" else "No" },
    phoneService = phoneService?.let { if (it) "Yes" else "No" },
    onlineSecurity = onlineSecurity,
    techSupport = techSupport,
    streamingTv = streamingTv,
    paperlessBilling = paperlessBilling?.let { if (it) "Yes" else "No" },
)

fun ChurnResponseDto.toDomain(): ChurnPrediction = ChurnPrediction(
    willChurn = churn,
    probability = probability,
)
