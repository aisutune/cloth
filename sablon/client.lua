-- PUSULA takimi: /pusula 0-3 giydirir, /pusulamodel test icin erkek MP modeline gecirir
local COLLECTION = 'pusula'   -- .ymt icindeki koleksiyon adi, degistirme
local TORSO      = 14         -- kol/el modeli. Eller yanlis gorunurse 1, 4 veya 6 dene
local COLORS     = { [0] = 'Gece', [1] = 'Kum', [2] = 'Cam', [3] = 'Kul' }

local function notify(msg)
    BeginTextCommandThefeedPost('STRING')
    AddTextComponentSubstringPlayerName(msg)
    EndTextCommandThefeedPostTicker(false, false)
end

RegisterCommand('pusula', function(_, args)
    local ped = PlayerPedId()
    if GetEntityModel(ped) ~= `mp_m_freemode_01` then
        notify('PUSULA sadece mp_m_freemode_01 ile calisir. Test icin: /pusulamodel')
        return
    end

    local tex = math.tointeger(tonumber(args[1] or '0') or 0) or 0
    if not COLORS[tex] then tex = 0 end

    SetPedComponentVariation(ped, 3, TORSO, 0, 0)   -- kollar / eller
    SetPedComponentVariation(ped, 8, 15, 0, 0)      -- ic giyim: bos
    SetPedComponentVariation(ped, 10, 0, 0, 0)      -- decal: bos
    SetPedCollectionComponentVariation(ped, 11, COLLECTION, 0, tex, 0) -- ceket
    SetPedCollectionComponentVariation(ped, 4,  COLLECTION, 0, tex, 0) -- pantolon
    notify(('PUSULA giyildi: %s'):format(COLORS[tex]))
end, false)

RegisterCommand('pusulamodel', function()
    local model = `mp_m_freemode_01`
    RequestModel(model)
    while not HasModelLoaded(model) do Wait(0) end
    SetPlayerModel(PlayerId(), model)
    SetPedDefaultComponentVariation(PlayerPedId())
    SetModelAsNoLongerNeeded(model)
end, false)
